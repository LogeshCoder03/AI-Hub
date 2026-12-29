from datetime import datetime, timezone
from sqlalchemy.orm import Session

from models.user import User
from models.session import AuthSession

def deactivate_account(db: Session, user_id: str):
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    try:
        user = (
            db.query(User)
            .filter(User.id == user_id)
            .with_for_update()
            .first()
        )
        if not user:
            return False

        user.is_active = False
        db.query(AuthSession).filter(
            AuthSession.user_id == user_id,
            AuthSession.revoked_at.is_(None),
        ).update(
            {"revoked_at": now},
            synchronize_session=False,
        )
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise

def activate_user(db: Session, user_id: str):
    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if not user:
        return False

    user.is_active = True
    db.commit()

    return True 