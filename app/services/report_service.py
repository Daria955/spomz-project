import json
import os
import uuid
from pathlib import Path
from fastapi import HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.background_job import BackgroundJob
from app.models.report import Report
from app.models.task import Task
from app.models.user import User
from app.services.audit import write_audit
from app.services.events import add_domain_event, publish_pending_events
from app.services.file_validation import validate_report_file_content
from app.worker import process_report_file

ALLOWED_REPORT_TYPES = {
    "Отчёт о мелком ремонте",
    "Отчёт о капитальном ремонте",
    "Отчёт об осмотре",
    "Отчёт о профилактике (ТО)",
    "Отчёт о диагностике",
    "Акт о списании оборудования",
    "Акт приёмки оборудования",
}


def queue_report_upload(db: Session, current_user: User, task_id: int, report_type: str, file: UploadFile):
    task = db.scalar(select(Task).where(Task.id == task_id))
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    if task.master_id != current_user.id:
        raise HTTPException(status_code=403, detail="Это не ваша задача")
    if task.status != "В работе":
        raise HTTPException(status_code=400, detail="Отчёт можно загрузить только для задачи В работе")
    if report_type not in ALLOWED_REPORT_TYPES:
        raise HTTPException(status_code=400, detail="Неизвестный тип отчёта")

    original_filename = file.filename or "report.docx"
    ext = os.path.splitext(original_filename)[1].lower() or ".docx"
    if ext not in settings.ALLOWED_REPORT_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Недопустимое расширение файла: {ext}")

    content = file.file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=400, detail=f"Файл слишком большой. Лимит: {settings.MAX_UPLOAD_SIZE_MB} MB")

    validate_report_file_content(original_filename, content)

    Path(settings.REPORTS_DIR).mkdir(parents=True, exist_ok=True)
    temp_path = os.path.join(settings.REPORTS_DIR, f"tmp_{uuid.uuid4().hex}{ext}")
    with open(temp_path, "wb") as f:
        f.write(content)

    celery_task = process_report_file.apply_async(
        kwargs={
            "task_id": task.id,
            "actor_user_id": current_user.id,
            "report_type": report_type,
            "temp_path": temp_path,
        },
        countdown=15,
    )
    job = BackgroundJob(
        job_type="report_upload",
        status="queued",
        payload=json.dumps({"task_id": task.id, "report_type": report_type}, ensure_ascii=False),
        celery_task_id=celery_task.id,
        created_by_user_id=current_user.id,
        result_message=None,
    )
    db.add(job)
    write_audit(db, current_user.id, "report.queue_upload", "task", task.id, f"celery_task_id={celery_task.id}; filename={original_filename}")
    db.commit()
    db.refresh(job)
    return {"task_id": task.id, "job_id": job.id, "celery_task_id": celery_task.id, "status": "queued"}


def finalize_report(db: Session, actor_user_id: int, task_id: int, report_type: str, final_path: str):
    task = db.scalar(select(Task).where(Task.id == task_id))
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    report = Report(
        task_id=task.id,
        report_type=report_type,
        file_path=final_path,
        created_by_user_id=actor_user_id,
    )
    db.add(report)
    task.status = "Выполнена"
    if task.request:
        task.request.status = "Выполнена"
    task.master.master_status = "Свободен"
    db.flush()
    write_audit(db, actor_user_id, "report.finalize", "report", report.id, final_path)
    add_domain_event(db, "task.completed", {"task_id": task.id, "report_id": report.id})
    db.commit()
    publish_pending_events(db)
    db.refresh(report)
    return report
