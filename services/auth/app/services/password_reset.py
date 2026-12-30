import secrets
import uuid

from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from models.user import PasswordResetToken
from utils.reset_token import hash_reset_token

from fastapi import HTTPException,status


def create_password_reset_token(
    db: Session,
    user_id: str,
):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    raw_token = secrets.token_urlsafe(32)

    rest_record = PasswordResetToken(
        id=str(uuid.uuid4()),
        user_id=user_id,
        token_hash=hash_reset_token(raw_token),
        created_at=now,
        expires_at=now + timedelta(minutes=15),
        used_at=None,
    )
    db.add(rest_record)
    db.commit()

    return raw_token


def consume_password_reset_token(
    db: Session,
    raw_token: str,
):
    token_hash = hash_reset_token(raw_token)

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    reset_record=db.query(PasswordResetToken).filter(
        PasswordResetToken.token_hash == token_hash,
        PasswordResetToken.used_at.is_(None),
        PasswordResetToken.expires_at > now,
    ).with_for_update().first()

    if not reset_record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This password reset link is invalid or has expired. Please request a new password reset link.",
        )

    reset_record.used_at = now

    return reset_record