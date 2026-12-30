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
from models.user import User
from utils.cookies import clear_auth_cookies, set_auth_cookie, set_csrf_cookie
from passlib.hash import pbkdf2_sha256
from dependencies import verify_csrf, get_current_user
from core.config import settings
from services.refresh import refresh_session
from services.sessions import create_login_session
from services.logout import revoke_session
from repository.session import (
    revoke_all_user_sessions,
)
from core.rate_limiter import limiter
from services.login_security import (
    record_failed_login,
    reset_failed_logins,
    is_account_locked,
)
from services.email_service import send_verification_email
from utils.csrf import generate_csrf_token
from services.email_verification import create_verification_token

router = APIRouter(prefix="", tags=["Auth"])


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
        content="Your account has been successfully registered! Please check your email and verify your account to get started.",
        status_code=status.HTTP_201_CREATED,
    )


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

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your email is not verified. Please check your inbox for the verification link.",
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Please verify your email address before resetting your password.",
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
    return {"message": "You have successfully logged in. Welcome back!"}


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
    return {
        "message": "Your authentication has been successfully refreshed. You can continue using your account."
    }   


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
    return {"message": "You have successfully logged out."}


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

    return {"message": "You have been successfully logged out from all devices."}


@router.get("/csrf")
def set_csrf_token(response: Response, current_user: User = Depends(get_current_user)):
    csrf_token = generate_csrf_token()
    set_csrf_cookie(response=response, csrf_token=csrf_token)
    return {"message": "Security token has been successfully set."}
