from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_admin, get_current_user, require_local_admin_write
from app.db.session import get_db
from app.schemas.user import UserCreate, UserRead
from app.services.user_service import create_user, delete_user, list_users_by_role

router = APIRouter()


@router.post('', response_model=UserRead)
def create_user_endpoint(
    payload: UserCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_local_admin_write),
):
    return create_user(db, current_user.id, payload)


@router.delete('/{user_id}')
def delete_user_endpoint(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_local_admin_write),
):
    return delete_user(db, current_user.id, user_id)


@router.get('/masters', response_model=list[UserRead])
def list_masters(db: Session = Depends(get_db), current_user=Depends(get_current_admin)):
    return list_users_by_role(db, 'master')


@router.get('/workers', response_model=list[UserRead])
def list_workers(db: Session = Depends(get_db), current_user=Depends(get_current_admin)):
    return list_users_by_role(db, 'worker')


@router.get('/me', response_model=UserRead)
def me(current_user=Depends(get_current_user)):
    return current_user
