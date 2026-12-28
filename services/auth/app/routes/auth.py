from fastapi import Request, APIRouter, status, Depends, HTTPException, Response
from fastapi.responses import JSONResponse
from schemas.auth import UserRegisterRequest, UserLoginRequest
from database.db import get_db
from sqlalchemy.orm import Session
from sqlalchemy import or_
from models.user import User
import uuid
from utils.token import create_access_token, create_refresh_token, verify_token
from utils.cookies import clear_auth_cookies, set_auth_cookie
from passlib.hash import pbkdf2_sha256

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
    access_token = create_access_token(user_id=user.id, session_id=str(uuid.uuid4()))
    refresh_token = create_refresh_token(user_id=user.id, session_id=str(uuid.uuid4()))
    set_auth_cookie(response, access_token, refresh_token)


@router.post("/logout")
def logout(response: Response):
    clear_auth_cookies(response)
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content="Logged out sucessfully"
    )