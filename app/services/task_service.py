from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.request import Request
from app.models.task import Task
from app.models.user import User
from app.services.audit import write_audit
from app.services.events import add_domain_event, publish_pending_events


def assign_task(db: Session, current_user, payload):
    request = db.scalar(select(Request).where(Request.id == payload.request_id))

    if not request:
        raise HTTPException(status_code=404, detail="Заявка не найдена")

    if request.status != "Создана":
        raise HTTPException(status_code=400, detail="Можно назначить только новую заявку")

    if request.equipment and request.equipment.status != "Активно":
        raise HTTPException(
            status_code=400,
            detail="Нельзя назначить задачу по неактивному оборудованию",
        )

    master = db.scalar(
        select(User).where(
            User.id == payload.master_id,
            User.is_active == True,
        )
    )

    if not master or master.role.name != "master":
        raise HTTPException(status_code=400, detail="Мастер не найден")

    if master.master_status == "Занят":
        raise HTTPException(status_code=400, detail="Мастер уже занят")

    task = Task(
        request_id=request.id,
        master_id=master.id,
        status="Назначена",
        comment=payload.comment,
        title="Задача на обслуживание",
        created_by_user_id=current_user.id,
    )

    db.add(task)
    request.status = "Назначена"
    master.master_status = "Занят"
    db.flush()

    write_audit(
        db,
        current_user.id,
        "task.assign",
        "task",
        task.id,
        f"request={request.id}, master={master.id}",
    )

    add_domain_event(
        db,
        "task.assigned",
        {
            "task_id": task.id,
            "request_id": request.id,
            "master_id": master.id,
        },
    )

    db.commit()
    publish_pending_events(db)
    db.refresh(task)

    return task


def start_task(db: Session, current_user, task_id: int):
    task = db.scalar(select(Task).where(Task.id == task_id))
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    if task.master_id != current_user.id:
        raise HTTPException(status_code=403, detail="Это не ваша задача")
    if task.status != "Назначена":
        raise HTTPException(status_code=400, detail="Недопустимый переход статуса")

    task.status = "В работе"
    if task.request:
        task.request.status = "В работе"
    write_audit(db, current_user.id, "task.start", "task", task.id, "Взяться за работу")
    db.commit()
    db.refresh(task)
    return task


def list_master_tasks(db: Session, current_user):
    return db.scalars(select(Task).where(Task.master_id == current_user.id, Task.status != "Выполнена")).all()


def list_master_history(db: Session, current_user):
    return db.scalars(select(Task).where(Task.master_id == current_user.id, Task.status == "Выполнена")).all()
