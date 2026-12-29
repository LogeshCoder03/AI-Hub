from database.db import SessionLocal
from repository.session import cleanup_old_sessions

def main():
    db=SessionLocal()

    try:
        deleted = cleanup_old_sessions(db)
        print(f"Deleted {deleted} old sessions")
    finally:
        db.close()


if __name__ == "__main__":
    main()

# python -m app.scripts.cleanup_sessions