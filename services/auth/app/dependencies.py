from fastapi import Request, Depends, HTTPException, status
from database.db import get_db
from sqlalchemy.orm import Session
from utils.token import verify_token
from core.config import settings
from repository.user import get_user_by_id
from models.user import User
import hmac
from utils.csrf import verify_csrf_token
from datetime import datetime,timezone
from models.session import AuthSession

async def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
)->User:
    token = request.cookies.get(settings.ACCESS_TOKEN_COOKIE)

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    payload = verify_token(token=token, expected_type="access")

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
        )

    user_id = payload.get("sub")
    session_id = payload.get("sid")

    if not user_id or not session_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token",
        )

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    auth_session=(
        db.query(
            AuthSession
        ).filter(
            AuthSession.id == session_id,
            AuthSession.user_id == user_id,
            AuthSession.revoked_at.is_(None),
            AuthSession.expires_at > now,
        ).first()
    )

    if not auth_session:
        raise HTTPException(401, "Session expired or revoked")

    user = get_user_by_id(db, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    if user.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account has been deleted",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )

    request.state.session_id=session_id
    
    return user

async def verify_csrf(request:Request):
    cookie_token=request.cookies.get(
        settings.CSRF_TOKEN_COOKIE
    )
    header_token=request.headers.get(
        settings.CSRF_HEADER_NAME
    )

    if not cookie_token or not header_token:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="CSRF token missing",
        )

    if not hmac.compare_digest(
        cookie_token,
        header_token
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="CSRF token mismatch",
        )

    if not verify_csrf_token(cookie_token):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid CSRF token",
        )

    return True