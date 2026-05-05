from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.db.session import get_db
from app.services.job_service import get_job_for_user

router = APIRouter()


@router.get('/{celery_task_id}')
def get_job(celery_task_id: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return get_job_for_user(db, current_user, celery_task_id)
