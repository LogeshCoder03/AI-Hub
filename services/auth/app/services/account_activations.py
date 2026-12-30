from datetime import datetime, timezone
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.user import User
from models.session import AuthSession
import uuid
import secrets
from utils.reset_token import hash_reset_token
from models.user import AccountActivationToken
from datetime import datetime, timezone, timedelta


def deactivate_account(db: Session, user_id: int):
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    try:
        user = db.query(User).filter(User.id == user_id).with_for_update().first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="We couldn't find an account associated with the provided information.",
            )

        user.is_active = False

        db.query(AuthSession).filter(
            AuthSession.user_id == user_id,
            AuthSession.revoked_at.is_(None),
        ).update(
            {"revoked_at": now},
            synchronize_session=False,
        )
        db.commit()

    except Exception:
        db.rollback()
        raise


def activation_request(db: Session, email: str):
    try:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        user = db.query(User).filter(User.email == email).first()

        existing_record = (
            db.query(AccountActivationToken)
            .filter(
                AccountActivationToken.user_id == user.id,
                AccountActivationToken.used_at.is_(None),
                AccountActivationToken.expires_at > now,
            )
            .with_for_update()
            .first()
        )

        if existing_record:
            raise HTTPException(
                detail="You already have an active activation link. Please use the existing link or wait 24 hours before requesting a new one.",
                status_code=status.HTTP_409_CONFLICT,
            )
        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="We couldn't find an account associated with the provided information.",
            )

        if user.is_active:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Your account is already active. No further activation is required.",
            )

        if user.is_deleted:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Your account has been scheduled for deletion. Please request account recovery to restore your account within 30 days",
            )

        raw_token = secrets.token_urlsafe(32)

        record = AccountActivationToken(
            id=str(uuid.uuid4()),
            user_id=user.id,
            token_hash=hash_reset_token(raw_token),
            created_at=now,
            expires_at=now + timedelta(days=1),
        )

        db.add(record)
        db.commit()

        return user.email, raw_token
    except:
        db.rollback()
        raise


def activation_confirm(db: Session, raw_token: str):
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    token_hash = hash_reset_token(raw_token)
    try:
        record = (
            db.query(AccountActivationToken)
            .filter(
                AccountActivationToken.token_hash == token_hash,
                AccountActivationToken.used_at.is_(None),
                AccountActivationToken.expires_at > now,
            )
            .with_for_update()
            .first()
        )
        if not record:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This activation link is invalid, expired, or has already been used. Please request a new activation link.",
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

        db.query(AccountActivationToken).filter(
            AccountActivationToken.user_id == user.id,
            AccountActivationToken.used_at.is_(None),
        ).update(
            {"used_at": now},
            synchronize_session=False,
        )

        db.commit()

    except Exception:
        db.rollback()
        raise
