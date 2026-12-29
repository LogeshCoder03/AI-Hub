import uuid

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from core.config import settings
from models.session import AuthSession

from utils.token import create_access_token, create_refresh_token, verify_token

from utils.token_hash import (
    hash_refresh_token,
)


def create_login_session(
    db: Session,
    user_id: str,
    ip_address:str=None,
    user_agent:str=None
):
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    session_id = str(uuid.uuid4())

    absolute_expiry = now + timedelta(days=settings.SESSION_MAX_LIFETIME_DAYS)

    refresh_expiry = min(
        now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS), absolute_expiry
    )

    access_token = create_access_token(
        user_id=user_id,
        session_id=session_id,
    )

    refresh_token = create_refresh_token(
        user_id=user_id,
        session_id=session_id,
        expires_delta=refresh_expiry - now,
    )
    
    refresh_payload = verify_token(
        refresh_token,
        expected_type="refresh",
    )

    session = AuthSession(
        id=session_id,
        user_id=str(user_id),
        refresh_token_hash=hash_refresh_token(refresh_token),
        refresh_jti=refresh_payload["jti"],
        created_at=now,
        last_used_at=now,
        expires_at=absolute_expiry,
        ip_address=ip_address,
        user_agent=user_agent
    )
    try:
        db.add(session)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return access_token, refresh_token
