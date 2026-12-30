from models.user import User
from sqlalchemy.orm import Session

def get_user_by_id(db:Session,id:int):
    return db.query(User).filter(
        User.id==id
    ).first()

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
