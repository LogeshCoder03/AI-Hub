from database.db import Base
from sqlalchemy import Column,Integer,String,Index,DateTime

class AuthSession(Base):
    __tablename__="auth_sessions"

    id=Column(
        String(36),
        primary_key=True,
    )
    user_id=Column(
        Integer,
        nullable=False,
        index=True
    )

    refresh_token_hash=Column(
        String(64),
        nullable=False
    )

    refresh_jti=Column(
        String(36),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
    )

    last_used_at = Column(
        DateTime(timezone=True),
        nullable=False,
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False,
    )

    revoked_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )
    user_agent = Column(String(512), nullable=True)
    ip_address = Column(String(45), nullable=True)

    __table_args=(
        Index(
            "ix_auth_sessions_user_revoked",
            "ix_auth_sessions_expires_at",
            "user_id",
            "revoked_at"
        )
    )
