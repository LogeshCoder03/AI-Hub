from sqlalchemy.orm import Session
from core.config import settings
from models.session import AuthSession
from datetime import datetime,timezone,timedelta


def get_active_sessions(db: Session, user_id: str):
    return (
        db.query(AuthSession)
        .filter(
            AuthSession.revoked_at.is_(None),
            AuthSession.user_id == user_id,
        )
        .order_by(AuthSession.last_used_at.desc())
        .all()
    )


def revoke_user_session(db: Session, user_id: str, session_id):
    session = (
        db.query(AuthSession)
        .filter(
            AuthSession.id == session_id,
            AuthSession.user_id == user_id,
            AuthSession.revoked_at.is_(None),
        )
        .first()
    )
    if not session:
        return False
    
    session.revoked_at=datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()

    return True

def revoke_all_user_sessions(db: Session, user_id: str):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    db.query(
        AuthSession
    ).filter(
        AuthSession.user_id==user_id,
        AuthSession.revoked_at.is_(None)
    ).update({
        AuthSession.revoked_at:now
    },synchronize_session=False)

    db.commit()

def cleanup_old_sessions(db: Session):
    now=datetime.now(timezone.utc).replace(
        tzinfo=None
    )
    retention_date=now-timedelta(days=settings.MAX_SESSION_RETENSION_HOURS)

    deleted_count=(
        db.query(
            AuthSession
        ).filter(
            AuthSession.revoked_at.is_not(None),
            AuthSession.revoked_at<retention_date
        ).delete(synchronize_session=False)
    )

    expired_count=(
        db.query(
            AuthSession
        ).filter(
            AuthSession.expires_at<retention_date,
            AuthSession.revoked_at.is_(None),
        )        .delete(synchronize_session=False)
    )
    db.commit()

    return deleted_count + expired_count