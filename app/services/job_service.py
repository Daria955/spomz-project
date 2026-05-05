from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.core.roles import ROLE_ADMIN
from app.models.background_job import BackgroundJob
from app.services.job_status import get_job_status


def get_job_for_user(db: Session, current_user, celery_task_id: str):
    job = db.scalar(select(BackgroundJob).where(BackgroundJob.celery_task_id == celery_task_id))
    if not job:
        raise HTTPException(status_code=404, detail='Задача не найдена')
    if current_user.role.name != ROLE_ADMIN and job.created_by_user_id != current_user.id:
        raise HTTPException(status_code=403, detail='Это не ваша фоновая задача')

    runtime_status = get_job_status(celery_task_id)
    return {
        'id': job.id,
        'status': runtime_status.get('status') if runtime_status else job.status,
        'celery_task_id': job.celery_task_id,
        'result_message': runtime_status.get('error') if runtime_status and runtime_status.get('status') == 'failed' else job.result_message,
        'job_type': job.job_type,
        'payload': job.payload,
    }
