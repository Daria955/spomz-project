from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_worker
from app.db.session import get_db
from app.services.request_service import get_my_active_requests, get_my_history_requests
from app.services.equipment_service import list_equipment_for_user

router = APIRouter()


@router.get('/dashboard')
def mobile_dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_worker)):
    return {
        "equipment": list_equipment_for_user(db, current_user),
        "active_requests": get_my_active_requests(db, current_user),
        "history_requests": get_my_history_requests(db, current_user),
    }
