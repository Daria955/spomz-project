from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.roles import ROLE_ADMIN, ROLE_MASTER, ROLE_WORKER
from app.db.session import get_db
from app.models.user import User
from fastapi import Request

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")


def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"], issuer=settings.APP_NAME)
        user_id = payload.get("sub")
        token_type = payload.get("type")
        if user_id is None or token_type != "access":
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.scalar(select(User).where(User.id == int(user_id), User.is_active == True))
    if not user:
        raise credentials_exception
    return user


def require_roles(*allowed_roles: str):
    def checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role.name not in allowed_roles:
            raise HTTPException(status_code=403, detail="Недостаточно прав")
        return current_user
    return checker


get_current_admin = require_roles(ROLE_ADMIN)
get_current_master = require_roles(ROLE_MASTER)
get_current_worker = require_roles(ROLE_WORKER)


def is_local_request(request: Request) -> bool:
    client_host = request.client.host if request.client else ""

    return client_host in {
        "127.0.0.1",
        "localhost",
        "::1",
    }


def require_local_admin_write(
    request: Request,
    current_user: User = Depends(get_current_admin),
) -> User:
    """
    Защита для опасных админских действий:
    удалить пользователя, создать пользователя, добавить оборудование,
    назначить задачу и т.п.

    Смысл:
    - смотреть данные можно по сети;
    - работать мобилке по IP можно;
    - Swagger работает;
    - но критичные изменения разрешены только с машины, где запущен backend.
    """

    if not is_local_request(request):
        raise HTTPException(
            status_code=403,
            detail="но но но мистер фиш",
        )

    return current_user