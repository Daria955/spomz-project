from datetime import datetime, timezone
from jose import JWTError, jwt
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.security import create_access_token, create_refresh_token, hash_access_code, verify_access_code
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.services.audit import write_audit


def login_by_access_code(db: Session, email: str, access_code: str):
    user = db.scalar(select(User).where(User.email == email, User.is_active == True))
    if not user or not verify_access_code(access_code, user.access_code_hash):
        write_audit(db, None, "auth.login_failed", "user", None, f"email={email}")
        db.commit()
        raise HTTPException(status_code=400, detail="Неверный email или access code")

    access_token = create_access_token(str(user.id))
    refresh_token, refresh_jti, expires_at = create_refresh_token(str(user.id))
    db.add(RefreshToken(user_id=user.id, token_hash=hash_access_code(refresh_token), token_jti=refresh_jti, expires_at=expires_at, is_revoked=False))
    write_audit(db, user.id, "auth.login_success", "user", user.id, "login")
    db.commit()
    return {"access_token": access_token, "refresh_token": refresh_token}


def refresh_access_token(db: Session, raw_refresh_token: str):
    try:
        payload = jwt.decode(raw_refresh_token, settings.SECRET_KEY, algorithms=["HS256"], issuer=settings.APP_NAME)
    except JWTError:
        raise HTTPException(status_code=401, detail="Недействительный refresh token")

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Неверный тип токена")

    user_id = payload.get("sub")
    token_jti = payload.get("jti")
    if not user_id or not token_jti:
        raise HTTPException(status_code=401, detail="Некорректный refresh token")

    matched_record = db.scalar(select(RefreshToken).where(RefreshToken.user_id == int(user_id), RefreshToken.token_jti == token_jti, RefreshToken.is_revoked == False))
    if not matched_record:
        raise HTTPException(status_code=401, detail="Refresh token отозван или не найден")
    if matched_record.expires_at < datetime.now(timezone.utc):
        matched_record.is_revoked = True
        db.commit()
        raise HTTPException(status_code=401, detail="Refresh token истёк")
    if not verify_access_code(raw_refresh_token, matched_record.token_hash):
        matched_record.is_revoked = True
        db.commit()
        raise HTTPException(status_code=401, detail="Refresh token повреждён")

    matched_record.is_revoked = True
    matched_record.last_used_at = datetime.now(timezone.utc)
    new_access_token = create_access_token(str(user_id))
    new_refresh_token, new_refresh_jti, expires_at = create_refresh_token(str(user_id))
    db.add(RefreshToken(user_id=int(user_id), token_hash=hash_access_code(new_refresh_token), token_jti=new_refresh_jti, expires_at=expires_at, is_revoked=False))
    write_audit(db, int(user_id), "auth.refresh", "user", int(user_id), "refresh token rotation")
    db.commit()
    return {"access_token": new_access_token, "refresh_token": new_refresh_token}


def revoke_all_refresh_tokens(db: Session, current_user):
    records = db.scalars(select(RefreshToken).where(RefreshToken.user_id == current_user.id, RefreshToken.is_revoked == False)).all()
    for record in records:
        record.is_revoked = True
    write_audit(db, current_user.id, "auth.logout_all", "user", current_user.id, f"revoked={len(records)}")
    db.commit()
    return {"revoked_tokens": len(records)}
