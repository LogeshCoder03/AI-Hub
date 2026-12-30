from datetime import datetime, timezone,timedelta
from sqlalchemy.orm import Session
from models.user import User
from models.session import AuthSession
from fastapi import HTTPException,status
from passlib.hash import pbkdf2_sha256

def hard_delete_user(db: Session, user_id: str):
    try:
        user = (
            db.query(User)
            .filter(User.id == int(user_id))
            .with_for_update()
            .first()
        )

        if not user:
            return False

        db.delete(user)
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise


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