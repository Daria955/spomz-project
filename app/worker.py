import json
import os
import shutil
from pathlib import Path
from celery import Celery
from sqlalchemy import select
from app.core.config import settings
from app.db.session import SessionLocal
from app.models.background_job import BackgroundJob
from app.services.cqrs_service import rebuild_equipment_dashboard_read
from app.services.job_status import set_job_status

celery_app = Celery("spomz", broker=settings.REDIS_URL, backend=settings.REDIS_URL)
celery_app.conf.broker_connection_retry_on_startup = True


@celery_app.task(name="app.worker.publish_domain_event")
def publish_domain_event(event_outbox_id: int, event_name: str, payload: str):
    set_job_status(f"event:{event_outbox_id}", {"status": "processed", "event_name": event_name, "payload": json.loads(payload)})
    db = SessionLocal()
    try:
        rebuild_equipment_dashboard_read(db)
    finally:
        db.close()
    return {"status": "processed", "event_name": event_name}


@celery_app.task(name="app.worker.process_report_file")
def process_report_file(task_id: int, actor_user_id: int, report_type: str, temp_path: str):
    from app.services.report_service import finalize_report

    set_job_status(process_report_file.request.id, {"status": "processing", "task_id": task_id})
    Path(settings.REPORTS_DIR).mkdir(parents=True, exist_ok=True)
    final_path = os.path.join(settings.REPORTS_DIR, os.path.basename(temp_path).replace("tmp_", "final_"))
    shutil.move(temp_path, final_path)

    db = SessionLocal()
    try:
        job = db.scalar(select(BackgroundJob).where(BackgroundJob.celery_task_id == process_report_file.request.id))
        if job:
            job.status = 'processing'
            db.commit()
        report = finalize_report(db, actor_user_id=actor_user_id, task_id=task_id, report_type=report_type, final_path=final_path)
        if job:
            job.status = 'done'
            job.result_message = f'report_id={report.id}'
            db.commit()
        set_job_status(process_report_file.request.id, {"status": "done", "report_id": report.id, "task_id": task_id})
        return {"status": "done", "report_id": report.id}
    except Exception as exc:
        job = db.scalar(select(BackgroundJob).where(BackgroundJob.celery_task_id == process_report_file.request.id))
        if job:
            job.status = 'failed'
            job.result_message = str(exc)[:1000]
            db.commit()
        set_job_status(process_report_file.request.id, {"status": "failed", "error": str(exc), "task_id": task_id})
        raise
    finally:
        db.close()
