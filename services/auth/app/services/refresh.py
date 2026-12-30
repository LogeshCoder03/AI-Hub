import hmac

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from core.config import settings

from models.session import AuthSession

from utils.token import (
    verify_token,
    create_access_token,
    create_refresh_token,
)

from utils.token_hash import (
    hash_refresh_token,
)


def refresh_session(db: Session, refresh_token: str):
    payload = verify_token(refresh_token, expected_type="refresh")

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your authentication is no longer valid. Please log in again to continue.",
        )

    session_id = payload["sid"]

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    try:
        session = (
            db.query(AuthSession)
            .filter(AuthSession.id == session_id)
            .with_for_update()
            .first()
        )

        if not session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Your session could not be found. Please log in again to continue.",
            )

        if session.revoked_at is not None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Your session is no longer active. Please log in again to continue.",
            )

        if session.expires_at <= now:
            session.expires_at = now
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Your session has expired. Please log in again to continue.",
            )

        incoming_hash = hash_refresh_token(refresh_token)

        token_matches = (
            hmac.compare_digest(session.refresh_token_hash, incoming_hash)
            and session.refresh_jti == payload["jti"]
            and str(session.user_id) == payload["sub"]
        )
        if not token_matches:
            # Previously rotated token reused.
            session.revoked_at = now
            db.commit()

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Your authentication is no longer valid. Please log in again to continue.",
            )

        remaining_lifetime = session.expires_at - now

        refresh_lifetime = min(
            timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS), remaining_lifetime
        )
        new_access_token = create_access_token(
            user_id=str(session.user_id),
            session_id=session.id,
        )

        new_refresh_token = create_refresh_token(
            user_id=str(session.user_id),
            session_id=session.id,
            expires_delta=refresh_lifetime,
        )

        new_payload = verify_token(
            new_refresh_token,
            expected_type="refresh",
        )
        session.refresh_token_hash = hash_refresh_token(new_refresh_token)

        session.refresh_jti = new_payload["jti"]

        session.last_used_at = now

        db.commit()

        return (
            new_access_token,
            new_refresh_token,
        )
    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise

