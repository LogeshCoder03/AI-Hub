import secrets
import uuid

from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from models.user import EmailVerificationToken, User
from utils.reset_token import hash_reset_token

from fastapi import HTTPException, status


def create_verification_token(
    db: Session,
    user_id: str,
):
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    raw_token = secrets.token_urlsafe(32)

    record = EmailVerificationToken(
        id=str(uuid.uuid4()),
        user_id=user_id,
        token_hash=hash_reset_token(raw_token),
        created_at=now,
        expires_at=now + timedelta(hours=24),
        used_at=None,
    )

    db.add(record)
    db.commit()

    return raw_token


def verify_user_email(db: Session, raw_token: str):

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    token_hash = hash_reset_token(raw_token)

    try:
        record = (
            db.query(EmailVerificationToken)
            .filter(
                EmailVerificationToken.token_hash == token_hash,
                EmailVerificationToken.used_at.is_(None),
                EmailVerificationToken.expires_at > now,
            )
            .with_for_update()
            .first()
        )
        if not record:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The verification link is invalid. Please request a new verification email.",
            )

        user = (
            db.query(User).filter(User.id == record.user_id).with_for_update().first()
        )

        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="We couldn't find an account associated with the provided information.",
            )

        record.used_at = now
        user.is_active = True
        user.is_verified = True

        db.query(EmailVerificationToken).filter(
            EmailVerificationToken.user_id == user.id,
            EmailVerificationToken.used_at.is_(None),
        ).update(
            {"used_at": now},
            synchronize_session=False,
        )

        db.commit()

    except Exception as e:
        db.rollback()
        raise


def issue_verification_token(db: Session, user_id: str):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    try:
        user = db.query(User).filter(User.id == user_id).with_for_update().first()

        db.query(EmailVerificationToken).filter(
            EmailVerificationToken.user_id == user.id,
            EmailVerificationToken.used_at.is_(None),
        ).update(
            {"used_at": now},
            synchronize_session=False,
        )
        # Generate a new secure token.
        raw_token = secrets.token_urlsafe(32)

        record = EmailVerificationToken(
            id=str(uuid.uuid4()),
            user_id=user_id,
            token_hash=hash_reset_token(raw_token),
            expires_at=now + timedelta(hours=24),
            created_at=now,
        )

        db.add(record)
        db.commit()

        return raw_token
    except Exception:
        db.rollback()
        raise
