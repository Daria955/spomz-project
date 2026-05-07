from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_admin, get_current_user, require_local_admin_write
from app.db.session import get_db
from app.schemas.equipment import EquipmentCreate, EquipmentRead
from app.services.equipment_service import create_equipment_with_acceptance_task, list_equipment_for_user

router = APIRouter()


@router.get('', response_model=list[EquipmentRead])
def list_equipment_endpoint(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return list_equipment_for_user(db, current_user)


@router.post('', response_model=EquipmentRead)
def create_equipment_endpoint(
    payload: EquipmentCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_local_admin_write),
):
    return create_equipment_with_acceptance_task(db, current_user, payload)
