from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from app.core.roles import ROLE_ADMIN, ROLE_MASTER, ROLE_WORKER
from app.models.equipment import Equipment
from app.models.request import Request
from app.models.task import Task
from app.services.audit import write_audit
from app.services.events import add_domain_event, publish_pending_events
from app.models.user import User


def list_equipment_for_user(db: Session, current_user):
    # Eager loading example for ORM optimization
    if current_user.role.name in {ROLE_ADMIN, ROLE_MASTER}:
        return db.scalars(select(Equipment).options(joinedload(Equipment.sensors))).unique().all()

    if current_user.role.name == ROLE_WORKER:
        # Рабочий должен выбирать оборудование при создании первой заявки.
        # Поэтому показываем активное оборудование, а не только оборудование,
        # по которому у рабочего уже были заявки.
        stmt = (
            select(Equipment)
            .where(Equipment.status == "Активно")
            .options(joinedload(Equipment.sensors))
            .order_by(Equipment.number)
        )
        return db.scalars(stmt).unique().all()

    return []


def create_equipment_with_acceptance_task(db: Session, current_user, payload):
    exists = db.scalar(select(Equipment).where(Equipment.number == payload.number))
    if exists:
        raise HTTPException(status_code=400, detail="Оборудование с таким номером уже существует")
    equipment = Equipment(
        number=payload.number,
        model=payload.model,
        commissioning_date=payload.commissioning_date,
        status="Ожидает приёмки",
        equipment_type=payload.equipment_type,
        created_by_user_id=current_user.id,
    )
    db.add(equipment)
    db.flush()
    task = Task(
        request_id=None,
        master_id=payload.responsible_master_id,
        status="Назначена",
        comment=f"Принять и оформить акт приёмки для оборудования {equipment.number}",
        title="Приёмка нового оборудования",
        created_by_user_id=current_user.id,
    )
    db.add(task)
    db.flush()
    write_audit(db, current_user.id, "equipment.create_with_acceptance_task", "equipment", equipment.id, equipment.number)
    add_domain_event(db, "task.assigned", {"task_id": task.id, "request_id": None, "master_id": payload.responsible_master_id, "equipment_id": equipment.id})
    db.commit()
    publish_pending_events(db)
    db.refresh(equipment)
    return equipment
