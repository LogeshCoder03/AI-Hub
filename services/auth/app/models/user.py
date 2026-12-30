from database.db import Base
from sqlalchemy import Column,Integer,String,Boolean,DateTime

class User(Base):
    __tablename__="user"
    id=Column(Integer,unique=True,autoincrement=True,primary_key=True)
    username=Column(String(100),nullable=False,unique=True,index=True)
    email=Column(String(100),nullable=False,unique=True)
    password=Column(String(1000),nullable=False)
    is_active = Column(Boolean,default=False)
    is_verified = Column(Boolean,default=False)
    is_admin = Column(Boolean,default=False)
    is_superuser = Column(Boolean,default=False)
    failed_login_attempts=Column(Integer,default=0,nullable=False)
    locked_until=Column(
        DateTime,
        nullable=True
    )
    is_deleted = Column(Boolean, default=False, nullable=False)
    scheduled_deletion_at=Column(
        DateTime,
        nullable=True
    )
    deleted_at = Column(DateTime, nullable=True)

class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), nullable=False, index=True)
    token_hash = Column(String(64), nullable=False, unique=True)
    expires_at = Column(DateTime, nullable=False)
    used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False)


class EmailVerificationToken(Base):
    __tablename__ = "email_verification_tokens"

    id = Column(String(36), primary_key=True)

    user_id = Column(
        String(36),
        nullable=False,
        index=True,
    )

    token_hash = Column(
        String(64),
        nullable=False,
        unique=True,
    )

    expires_at = Column(DateTime, nullable=False)

    used_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, nullable=False)

class AccountRecoveryToken(Base):
    __tablename__ = "account_recovery_tokens"

    id = Column(String(64), primary_key=True)

    user_id = Column(
        Integer,
        nullable=False
    )

    token_hash = Column(String(64), nullable=False, unique=True)

    expires_at = Column(DateTime(timezone=True), nullable=False)

    used_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime,
    )

class AccountActivationToken(Base):
    __tablename__ = "account_activation_tokens"

    id = Column(String(64), primary_key=True)

    user_id = Column(
        Integer,
        nullable=False
    )

    token_hash = Column(String(64), nullable=False, unique=True)

    expires_at = Column(DateTime(timezone=True), nullable=False)

    used_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime,
    )