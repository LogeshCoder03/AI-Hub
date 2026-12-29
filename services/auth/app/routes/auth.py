from fastapi import (
    Request,
    APIRouter,
    status,
    Depends,
    HTTPException,
    Response,
    BackgroundTasks,
)
from fastapi.responses import JSONResponse
from schemas.auth import UserRegisterRequest, UserLoginRequest
from database.db import get_db
from sqlalchemy.orm import Session
from sqlalchemy import or_
from models.user import User, PasswordResetToken,EmailVerificationToken
from models.session import AuthSession
from utils.cookies import clear_auth_cookies, set_auth_cookie
from passlib.hash import pbkdf2_sha256
from dependencies import verify_csrf, get_current_user
from core.config import settings
from services.refresh import refresh_session
from services.sessions import create_login_session
from services.logout import revoke_session
from repository.session import (
    get_active_sessions,
    revoke_user_session,
    revoke_all_user_sessions,
)
from schemas.session import SessionResponse
from core.rate_limiter import limiter
from services.login_security import (
    record_failed_login,
    reset_failed_logins,
    is_account_locked,
)
from services.password_reset import (
    consume_password_reset_token,
    create_password_reset_token,
)
from schemas.password_reset import ResetPasswordRequest
from datetime import datetime, timezone
from services.email_service import (send_password_reset_email, 
                                    send_verification_email)
from services.email_verification import (create_verification_token,
                                         verify_user_email,
                                         issue_verification_token)
from schemas.email_verification import (
    VerifyEmailRequest,
    ResendVerificationRequest
)


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register")
def register_user(
    user_payload: UserRegisterRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> JSONResponse:
    is_user_exists = (
        db.query(User)
        .filter(
            or_(
                User.email == user_payload.email, User.username == user_payload.username
            )
        )
        .first()
    )
    if is_user_exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Looks like those account details are already tied to an existing profile. Try signing in instead, or use a different username or email.",
        )
    hashed_password = pbkdf2_sha256.hash(user_payload.password)
    __user = user_payload.model_dump()
    __user["password"] = hashed_password
    user = User(**__user)
    db.add(user)
    db.commit()
    verification_token = create_verification_token(
        db=db,
        user_id=str(user.id),
    )

    background_tasks.add_task(
        send_verification_email,
        user.email,
        verification_token,
    )
    return JSONResponse(
        content="User registred successfully", status_code=status.HTTP_201_CREATED
    )


@router.post("/verify-email")
def verify_mail(
    data: VerifyEmailRequest,
    db: Session = Depends(get_db),
):
    verify_user_email(db=db,raw_token=data.token)

    return {
        "message": "Email verified successfully"
    }

@router.post("/resend-verification")
def resend_verification(
    data: ResendVerificationRequest,
    background_tasks: BackgroundTasks,
    response: Response,
    db: Session = Depends(get_db),
):
    user=(
        db.query(User).filter(
            User.email==data.email
        ).first()
    )
    if user and not user.is_active and user.is_verified:
        token = issue_verification_token(db, str(user.id))

        if token:
            background_tasks.add_task(
                send_verification_email,
                user.email,
                token,
            )
    response.headers["Cache-Control"] = "no-store"

    return {
        "message": "If the account exists and needs verification, a verification email will be sent."
    }


@router.post("/login")
@limiter.limit("5/minute")
def login(
    request: Request,
    payload: UserLoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.username == payload.username).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No account found with these credentials.",
        )

    if is_account_locked(user):
        raise HTTPException(
            status_code=status.HTTP_423_LOCKED,
            detail="Account temporarily locked. Try again later.",
        )

    if not user.is_active and not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your email is not verified. Please check your inbox for the verification link.",
        )

    is_valid_password = pbkdf2_sha256.verify(payload.password, user.password)

    if not is_valid_password:
        record_failed_login(db, user)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The email or password you entered is incorrect.",
        )

    reset_failed_logins(db, user)
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    access_token, refresh_token = create_login_session(
        db, str(user.id), ip_address, user_agent
    )
    set_auth_cookie(response, access_token, refresh_token)


@router.post(
    "/refresh",
    dependencies=[Depends(verify_csrf)],
)
def refresh_token(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    refresh_token = request.cookies.get(settings.REFRESH_TOKEN_COOKIE)

    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token missing",
        )
    access_token, new_refresh_token = refresh_session(
        db=db,
        refresh_token=refresh_token,
    )
    set_auth_cookie(
        response=response,
        access_token=access_token,
        refresh_token=new_refresh_token,
    )
    response.headers["Cache-Control"] = "no-store"
    return {"message": "Session refreshed"}


@router.post(
    "/logout",
    dependencies=[Depends(verify_csrf)],
)
def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    session_id = request.state.session_id

    revoke_session(
        db=db,
        session_id=session_id,
        user_id=str(current_user.id),
    )

    clear_auth_cookies(response)

    response.headers["Cache-Control"] = "no-store"


@router.get("/sessions", response_model=list[SessionResponse])
def list_sessions(
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    sessions = get_active_sessions(
        db=db,
        user_id=str(current_user.id),
    )
    current_session_id = request.state.session_id

    return [
        SessionResponse(
            id=session.id,
            user_agent=session.user_agent,
            ip_address=session.ip_address,
            created_at=session.created_at,
            last_used_at=session.last_used_at,
            expires_at=session.expires_at,
            is_current=session.id == current_session_id,
        )
        for session in sessions
    ]


@router.delete(
    "/sessions/{session_id}",
    dependencies=[Depends(verify_csrf)],
)
def revoke_session_view(
    request: Request,
    response: Response,
    session_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    revoked = revoke_user_session(
        db=db,
        session_id=session_id,
        user_id=str(current_user.id),
    )
    if not revoked:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found",
        )
    if request.state.session_id == session_id:
        clear_auth_cookies(response)

    return {"message": "Session revoked successfully"}


@router.post(
    "/logout-all",
    dependencies=[Depends(verify_csrf)],
)
def logout_all(
    response: Response,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    revoke_all_user_sessions(
        db=db,
        user_id=str(current_user.id),
    )

    clear_auth_cookies(response)

    response.headers["Cache-Control"] = "no-store"

    return {"message": "Logged out from all devices successfully"}


@router.post("/forgot-password")
def forgot_password(
    email: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.email == email).first()
    if user and user.is_active:
        reset_token = create_password_reset_token(
            db=db,
            user_id=str(user.id),
        )
        background_tasks.add_task(send_password_reset_email, user.email, reset_token)
    return {
        "message": (
            "If an account exists with that email, "
            "password reset instructions will be sent."
        )
    }


@router.post("/reset-password")
def reset_user_password(data: ResetPasswordRequest,db: Session=Depends(get_db) ):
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
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid reset token")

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
        return {"message": "Password reset successfully"}

    except Exception:
        db.rollback()
        raise
