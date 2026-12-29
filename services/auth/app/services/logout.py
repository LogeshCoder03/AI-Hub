from sqlalchemy.orm import Session
from models.session import AuthSession
from datetime import datetime, timezone


def revoke_session(
    db: Session,
    session_id: str,
    user_id: str,
):
    session = (
        db.query(AuthSession)
        .filter(
            AuthSession.id == session_id,
            AuthSession.user_id == user_id,
            AuthSession.revoked_at.is_(None),
        )
        .with_for_update()
        .first()
    )

    if session:
        session.revoked_at = datetime.now(timezone.utc).replace(tzinfo=None)

        db.commit()

    return True


def revoke_all_sessions(
    db: Session,
    user_id: str,
):
    db.query(AuthSession).filter(
        AuthSession.user_id == user_id,
        AuthSession.revoked_at.is_(None),
    ).update(
        {AuthSession.revoked_at: datetime.now(timezone.utc).replace(tzinfo=None)},
        synchronize_session=False,
    )
