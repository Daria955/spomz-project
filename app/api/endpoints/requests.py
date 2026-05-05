from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.api.deps import get_current_worker
from app.db.session import get_db
from app.schemas.request import RequestCreate, RequestRead
from app.core.config import settings
from app.services.rate_limit import check_rate_limit
from app.services.request_service import create_request, get_my_active_requests, get_my_history_requests

router = APIRouter()


@router.post('', response_model=RequestRead)
def create_request_endpoint(payload: RequestCreate, request: Request, db: Session = Depends(get_db), current_user=Depends(get_current_worker)):
    check_rate_limit(request, bucket="requests_create", limit=settings.RATE_LIMIT_REQUESTS_PER_MINUTE)
    return create_request(db, current_user, payload)


@router.get('/my/active', response_model=list[RequestRead])
def my_active_requests(db: Session = Depends(get_db), current_user=Depends(get_current_worker)):
    return get_my_active_requests(db, current_user)


@router.get('/my/history', response_model=list[RequestRead])
def my_history_requests(db: Session = Depends(get_db), current_user=Depends(get_current_worker)):
    return get_my_history_requests(db, current_user)
