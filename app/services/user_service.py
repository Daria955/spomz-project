from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.core.security import hash_access_code
from app.models.role import Role
from app.models.user import User
from app.services.audit import write_audit
from app.models.task import Task
from app.models.request import Request


def create_user(db: Session, actor_user_id: int, payload):
    role = db.scalar(select(Role).where(Role.name == payload.role_name))
    if not role:
        raise HTTPException(status_code=400, detail="Роль не найдена")
    exists = db.scalar(select(User).where(User.email == payload.email))
    if exists:
        raise HTTPException(status_code=400, detail="Пользователь уже существует")
    user = User(
        full_name=payload.full_name,
        phone=payload.phone,
        email=payload.email,
        role_id=role.id,
        access_code_hash=hash_access_code(payload.access_code),
        master_status="Свободен" if role.name == "master" else None,
        created_by_user_id=actor_user_id,
        is_active=True,
    )
    db.add(user)
    db.flush()
    write_audit(db, actor_user_id, "user.create", "user", user.id, f"Создан пользователь {user.email}")
    db.commit()
    db.refresh(user)
    return user


def list_users_by_role(db: Session, role_name: str):
    return db.scalars(
        select(User)
        .join(Role)
        .where(Role.name == role_name, User.is_active == True)
        .order_by(User.id)
    ).all()


def delete_user(db: Session, actor_user_id: int, user_id: int):
    if actor_user_id == user_id:
        raise HTTPException(status_code=400, detail="Нельзя удалить самого себя")

    user = db.get(User, user_id)

    if not user or not user.is_active:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if user.role.name == "admin":
        raise HTTPException(status_code=400, detail="Администратора нельзя удалить через список сотрудников")

    if user.role.name == "master":
        active_task = db.scalar(
            select(Task).where(
                Task.master_id == user.id,
                Task.status.in_(["Назначена", "В работе"]),
            )
        )

        if active_task:
            raise HTTPException(
                status_code=400,
                detail="Нельзя удалить мастера, у которого есть активные задачи",
            )

    if user.role.name == "worker":
        active_request = db.scalar(
            select(Request).where(
                Request.user_id == user.id,
                Request.status.in_(["Создана", "Назначена", "В работе"]),
            )
        )

        if active_request:
            raise HTTPException(
                status_code=400,
                detail="Нельзя удалить рабочего, у которого есть активные заявки",
            )

    user.is_active = False

    write_audit(
        db,
        actor_user_id,
        "user.delete",
        "user",
        user.id,
        f"Удалён пользователь {user.email}",
    )

    db.commit()

    return {"detail": "Пользователь удалён"}
