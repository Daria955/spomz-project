import secrets
from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.schemas.auth import LoginByAccessCode, RefreshTokenRequest, Token
from app.services.auth_service import login_by_access_code, refresh_access_token, revoke_all_refresh_tokens
from app.services.rate_limit import check_rate_limit

router = APIRouter()


def _set_csrf_cookie(response: Response):
    csrf = secrets.token_urlsafe(24)
    response.set_cookie(
        key=settings.CSRF_COOKIE_NAME,
        value=csrf,
        httponly=False,
        secure=settings.ENFORCE_HTTPS,
        samesite="lax",
        max_age=60 * 60 * 8,
    )


@router.get('/csrf')
def issue_csrf(response: Response):
    _set_csrf_cookie(response)
    return {"detail": "csrf token cookie set", "header_name": settings.CSRF_HEADER_NAME}


@router.post('/login', response_model=Token)
def login(payload: LoginByAccessCode, request: Request, response: Response, db: Session = Depends(get_db)):
    check_rate_limit(request, bucket="login", limit=settings.RATE_LIMIT_LOGIN_PER_MINUTE)
    token_pair = login_by_access_code(db, payload.email, payload.access_code)
    _set_csrf_cookie(response)
    response.headers["Cache-Control"] = "no-store"
    return Token(**token_pair)


@router.post('/refresh', response_model=Token)
def refresh_token(payload: RefreshTokenRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    check_rate_limit(request, bucket="refresh", limit=settings.RATE_LIMIT_LOGIN_PER_MINUTE * 2)
    token_pair = refresh_access_token(db, payload.refresh_token)
    _set_csrf_cookie(response)
    response.headers["Cache-Control"] = "no-store"
    return Token(**token_pair)


@router.post('/logout-all')
def logout_all(response: Response, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    response.delete_cookie(settings.CSRF_COOKIE_NAME)
    return revoke_all_refresh_tokens(db, current_user)
