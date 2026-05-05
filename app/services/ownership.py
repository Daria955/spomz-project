from fastapi import HTTPException
from app.core.roles import ROLE_ADMIN


def ensure_owner_or_admin(current_user, owner_id: int):
    if current_user.role.name == ROLE_ADMIN:
        return
    if current_user.id != owner_id:
        raise HTTPException(status_code=403, detail="Это не ваш объект")
