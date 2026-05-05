from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_admin, get_current_master, require_local_admin_write
from app.db.session import get_db
from app.schemas.task import TaskAssign, TaskRead
from app.services.task_service import assign_task, list_master_history, list_master_tasks, start_task

router = APIRouter()


@router.post('/assign', response_model=TaskRead)
def assign_task_endpoint(
    payload: TaskAssign,
    db: Session = Depends(get_db),
    current_user=Depends(require_local_admin_write),
):
    return assign_task(db, current_user, payload)


@router.post('/{task_id}/start', response_model=TaskRead)
def start_task_endpoint(task_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_master)):
    return start_task(db, current_user, task_id)


@router.get('/my/active', response_model=list[TaskRead])
def my_active_tasks(db: Session = Depends(get_db), current_user=Depends(get_current_master)):
    return list_master_tasks(db, current_user)


@router.get('/my/history', response_model=list[TaskRead])
def my_history_tasks(db: Session = Depends(get_db), current_user=Depends(get_current_master)):
    return list_master_history(db, current_user)
