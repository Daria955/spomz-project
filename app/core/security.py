from datetime import datetime, timedelta, timezone
import secrets
from jose import jwt
from passlib.context import CryptContext
from app.core.config import settings

ALGORITHM = "HS256"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_access_code(plain_access_code: str, hashed_access_code: str) -> bool:
    return pwd_context.verify(plain_access_code, hashed_access_code)


def hash_access_code(access_code: str) -> str:
    return pwd_context.hash(access_code)


def _create_token(subject: str, expires_delta, token_type: str) -> tuple[str, str]:
    now = datetime.now(timezone.utc)
    jti = secrets.token_urlsafe(24)
    to_encode = {
        "sub": subject,
        "type": token_type,
        "iat": now,
        "nbf": now,
        "exp": now + expires_delta,
        "jti": jti,
        "iss": settings.APP_NAME,
    }
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM), jti


def create_access_token(subject: str) -> str:
    token, _ = _create_token(subject, timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES), "access")
    return token


def create_refresh_token(subject: str) -> tuple[str, str, datetime]:
    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    token, jti = _create_token(subject, timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS), "refresh")
    return token, jti, expires_at
