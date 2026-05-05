from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_master
from app.db.session import get_db
from app.services.task_service import list_master_history, list_master_tasks

router = APIRouter()


@router.get('/dashboard')
def web_dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_master)):
    return {
        "active_tasks": list_master_tasks(db, current_user),
        "task_history": list_master_history(db, current_user),
    }
