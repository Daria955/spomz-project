from fastapi import APIRouter, Depends, File, Form, UploadFile, Request
from sqlalchemy.orm import Session
from app.api.deps import get_current_admin, get_current_master
from app.db.session import get_db
from app.core.config import settings
from app.services.rate_limit import check_rate_limit
from app.services.report_service import queue_report_upload
from app.models.report import Report

router = APIRouter()


@router.post('/upload')
def upload_report(task_id: int = Form(...), report_type: str = Form(...), file: UploadFile = File(...), request: Request = None, db: Session = Depends(get_db), current_user=Depends(get_current_master)):
    if request is not None:
        check_rate_limit(request, bucket="report_upload", limit=max(10, settings.RATE_LIMIT_REQUESTS_PER_MINUTE // 6))
    return queue_report_upload(db, current_user, task_id, report_type, file)


@router.get('')
def list_reports(db: Session = Depends(get_db), current_user=Depends(get_current_admin)):
    return db.query(Report).all()
