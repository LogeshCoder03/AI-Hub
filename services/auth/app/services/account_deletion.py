from datetime import datetime, timezone,timedelta
from sqlalchemy.orm import Session
from models.user import User
from models.session import AuthSession
from fastapi import HTTPException,status
from passlib.hash import pbkdf2_sha256
from models.user import AccountRecoveryToken
from utils.reset_token import hash_reset_token
import uuid
import secrets



def delete_account(
    db: Session,
    user_id: str,
    password: str,
):
    try:
        user = (
            db.query(User)
            .filter(
                User.id == user_id,
                User.is_deleted.is_(False),
            )
            .with_for_update()
            .first()
        )

        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="We couldn't find an account associated with the provided information.",
            )
        
        is_valid_password = pbkdf2_sha256.verify(password, user.password)

        if not is_valid_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please provide a valid credentials",
            )

        now = datetime.now(timezone.utc).replace(tzinfo=None)

        user.is_deleted = True
        user.is_active = False
        user.deleted_at = now
        user.scheduled_deletion_at = now + timedelta(days=30)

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

def recovery_request(db: Session, email: str):
    try:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        user = db.query(User).filter(User.email == email).first()
        existing_record = (
            db.query(AccountRecoveryToken)
            .filter(
                AccountRecoveryToken.user_id==user.id,
                AccountRecoveryToken.used_at.is_(None),
                AccountRecoveryToken.expires_at > now,
            )
            .with_for_update()
            .first()
        )            

        if existing_record:
            raise HTTPException(
                detail="You already have an active recovery link. Please use the existing link or wait 24 hours before requesting a new one.",
                status_code=status.HTTP_409_CONFLICT
            )

        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="We couldn't find an account associated with the provided information.",
            )


        if not user.is_deleted:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Your account is not scheduled for deletion. No recovery is required",
            )

        if user.scheduled_deletion_at <= now:
            raise HTTPException(
                status_code=status.HTTP_410_GONE,
                detail="This account has been permanently deleted and can no longer be recovered.",
            )

        raw_token = secrets.token_urlsafe(32)

        record = AccountRecoveryToken(
            id=str(uuid.uuid4()),
            user_id=user.id,
            token_hash=hash_reset_token(raw_token),
            created_at=now,
            expires_at=now + timedelta(days=1),
        )

        db.add(record)
        db.commit()

        return user.email,raw_token
    except:
        db.rollback()
        raise


def recovery_confirm(db: Session, raw_token: str):
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    token_hash = hash_reset_token(raw_token)
    try:
        record = (
            db.query(AccountRecoveryToken)
            .filter(
                AccountRecoveryToken.token_hash == token_hash,
                AccountRecoveryToken.used_at.is_(None),
                AccountRecoveryToken.expires_at > now,
            )
            .with_for_update()
            .first()
        )
        if not record:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This recovery link is invalid, expired, or has already been used. Please request a new recovery link.",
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
        user.is_deleted=False
        user.scheduled_deletion_at=None

        db.query(AccountRecoveryToken).filter(
            AccountRecoveryToken.user_id == user.id,
            AccountRecoveryToken.used_at.is_(None),
        ).update(
            {"used_at": now},
            synchronize_session=False,
        )

        db.commit()

    except Exception:
        db.rollback()
        raise
