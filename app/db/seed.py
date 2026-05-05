from sqlalchemy import select
from app.core.roles import ROLE_ADMIN, ROLE_MASTER, ROLE_WORKER
from app.core.security import hash_access_code
from app.db.session import SessionLocal
from app.models.role import Role
from app.models.user import User
from app.models.equipment import Equipment


def seed_roles():
    db = SessionLocal()
    try:
        for name in [ROLE_ADMIN, ROLE_MASTER, ROLE_WORKER]:
            role = db.scalar(select(Role).where(Role.name == name))
            if not role:
                db.add(Role(name=name))
        db.commit()
    finally:
        db.close()


def seed_demo_users():
    db = SessionLocal()
    try:
        admin_role = db.scalar(select(Role).where(Role.name == ROLE_ADMIN))
        master_role = db.scalar(select(Role).where(Role.name == ROLE_MASTER))
        worker_role = db.scalar(select(Role).where(Role.name == ROLE_WORKER))

        demo_users = [
            {
                "full_name": "System Admin",
                "phone": "0000000000",
                "email": "admin@spomz.local",
                "access_code": "admin123",
                "role_id": admin_role.id,
                "master_status": None,
            },
            {
                "full_name": "Мастер Иван Петров",
                "phone": "79000000001",
                "email": "master1@spomz.local",
                "access_code": "master123",
                "role_id": master_role.id,
                "master_status": "Свободен",
            },
            {
                "full_name": "Мастер Анна Смирнова",
                "phone": "79000000002",
                "email": "master2@spomz.local",
                "access_code": "master123",
                "role_id": master_role.id,
                "master_status": "Свободен",
            },
            {
                "full_name": "Работник Алексей Орлов",
                "phone": "79000000003",
                "email": "worker1@spomz.local",
                "access_code": "worker123",
                "role_id": worker_role.id,
                "master_status": None,
            },
            {
                "full_name": "Работник Мария Белова",
                "phone": "79000000004",
                "email": "worker2@spomz.local",
                "access_code": "worker123",
                "role_id": worker_role.id,
                "master_status": None,
            },
        ]

        for item in demo_users:
            exists = db.scalar(select(User).where(User.email == item["email"]))
            if exists:
                continue

            db.add(User(
                full_name=item["full_name"],
                phone=item["phone"],
                email=item["email"],
                access_code_hash=hash_access_code(item["access_code"]),
                role_id=item["role_id"],
                is_active=True,
                master_status=item["master_status"],
                created_by_user_id=None,
            ))

        db.commit()
    finally:
        db.close()

def seed_demo_equipment():
    db = SessionLocal()
    try:
        demo_equipment = [
            {"number": "Печь №1", "model": "Прометей-1200", "equipment_type": "furnace"},
            {"number": "Печь №2", "model": "ТермоСталь-900", "equipment_type": "furnace"},
            {"number": "Станок №1", "model": "Прокат-М", "equipment_type": "rolling_mill"},
        ]

        for item in demo_equipment:
            exists = db.scalar(select(Equipment).where(Equipment.number == item["number"]))
            if exists:
                continue

            db.add(Equipment(
                number=item["number"],
                model=item["model"],
                equipment_type=item["equipment_type"],
                status="Активно",
                created_by_user_id=None,
            ))

        db.commit()
    finally:
        db.close()
