from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.equipment import Equipment
from app.models.request import Request
from app.services.audit import write_audit
from app.services.ownership import ensure_owner_or_admin

REQUEST_STATES = ["Создана", "Назначена", "В работе", "Выполнена"]


def create_request(db: Session, current_user, payload):
    equipment = db.scalar(select(Equipment).where(Equipment.id == payload.equipment_id))
    if not equipment:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")
    request = Request(
        user_id=current_user.id,
        equipment_id=payload.equipment_id,
        description=payload.description,
        status="Создана",
    )
    db.add(request)
    db.flush()
    write_audit(db, current_user.id, "request.create", "request", request.id, payload.description)
    db.commit()
    db.refresh(request)
    return request


def get_my_active_requests(db: Session, current_user):
    return db.scalars(select(Request).where(Request.user_id == current_user.id, Request.status != "Выполнена")).all()


def get_my_history_requests(db: Session, current_user):
    return db.scalars(select(Request).where(Request.user_id == current_user.id, Request.status == "Выполнена")).all()


def get_request_for_update(db: Session, current_user, request_id: int):
    request = db.scalar(select(Request).where(Request.id == request_id))
    if not request:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    ensure_owner_or_admin(current_user, request.user_id)
    return request
