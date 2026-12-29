from fastapi import Request, APIRouter, status, Depends, HTTPException, Response
from fastapi.responses import JSONResponse
from schemas.auth import UserRegisterRequest, UserLoginRequest
from database.db import get_db
from sqlalchemy.orm import Session
from sqlalchemy import or_
from models.user import User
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

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register")
def register_user(
    user_payload: UserRegisterRequest, db: Session = Depends(get_db)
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
    return JSONResponse(
        content="User registred successfully", status_code=status.HTTP_201_CREATED
    )


@router.post("/login")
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
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your email is not verified. Please check your inbox for the verification link.",
        )
    is_valid_password = pbkdf2_sha256.verify(payload.password, user.password)
    if not is_valid_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The email or password you entered is incorrect.",
        )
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
            status_code=401,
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
