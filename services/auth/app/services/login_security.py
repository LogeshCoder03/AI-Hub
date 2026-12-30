from sqlalchemy.orm import Session
from models.user import  User
from datetime import datetime,timezone,timedelta

MAX_FAILED_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 15

def reset_failed_logins(db: Session, user: User):
    user.failed_login_attempts = 0
    user.locked_until = None

    db.commit()

def is_account_locked(user:User)->bool:
    if not user.locked_until:
        return False

    now=datetime.now(timezone.utc).replace(tzinfo=None)

    if user.locked_until > now:
        return True

    return False

def record_failed_login(db:Session,user:User):
    user.failed_login_attempts+=1

    if user.failed_login_attempts >= MAX_FAILED_ATTEMPTS:
        user.locked_until=(
            datetime.now(timezone.utc).replace(tzinfo=None)+timedelta(minutes=LOCKOUT_DURATION_MINUTES)
        )

    db.commit()

