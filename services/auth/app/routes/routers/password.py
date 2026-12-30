from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from database.db import get_db
from models.user import User, PasswordResetToken
from models.session import AuthSession
from schemas.password_reset import ResetPasswordRequest
from services.password_reset import (
    create_password_reset_token,
    consume_password_reset_token,
)
from services.email_service import send_password_reset_email
from passlib.hash import pbkdf2_sha256

router = APIRouter(prefix="", tags=["Auth"])


@router.post("/forgot-password")
def forgot_password(
    email: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="We couldn't find an account associated with the provided information.",
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Please verify your email address before resetting your password.",
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Your account is currently deactivated. Please reactivate your account before resetting your password.",
        )
    if user.deleted_at:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Your account is scheduled for deletion. Please recover your account before resetting your password.",
        )
    reset_token = create_password_reset_token(
        db=db,
        user_id=str(user.id),
    )
    # background_tasks.add_task(send_password_reset_email, user.email, reset_token)
    return JSONResponse(
        content="If an account exists with that email,password reset instructions will be sent.",
        status_code=status.HTTP_200_OK,
    )


@router.post("/reset-password")
def reset_user_password(data: ResetPasswordRequest, db: Session = Depends(get_db)):
    try:
        reset_record = consume_password_reset_token(
            db=db,
            raw_token=data.token,
        )
        user = (
            db.query(User)
            .filter(User.id == reset_record.user_id)
            .with_for_update()
            .first()
        )
        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="We couldn't find an account associated with the provided information.",
            )

        user.password = pbkdf2_sha256.hash(data.new_password.get_secret_value())
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        db.query(PasswordResetToken).filter(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.used_at.is_(None),
        ).update(
            {PasswordResetToken.used_at: now},
            synchronize_session=False,
        )

        # Revoke all existing login sessions.
        db.query(AuthSession).filter(
            AuthSession.user_id == str(user.id),
            AuthSession.revoked_at.is_(None),
        ).update(
            {"revoked_at": now},
            synchronize_session=False,
        )

        db.commit()
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content="Your password has been successfully changed.",
        )

    except Exception:
        db.rollback()
        raise
