from fastapi import APIRouter, Response, Depends, status,BackgroundTasks
from fastapi.responses import JSONResponse
from dependencies import get_current_user
from sqlalchemy.orm import Session
from schemas.auth import DeleteAccountRequest
from models.user import User
from database.db import get_db
from utils.cookies import clear_auth_cookies
from services.account_deletion import delete_account,recovery_confirm,recovery_request
from services.account_activations import (
    activation_confirm,
    activation_request,
    deactivate_account,
)
from utils.cookies import clear_auth_cookies
from schemas.auth import AccountReActivationRequest, VerifyActivationRequest
from services.email_service import send_activation_mail,send_recovery_mail

router = APIRouter(prefix="/account", tags=["Auth"])


@router.delete("/delete")
def delete_my_account(
    data: DeleteAccountRequest,
    response: Response,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    delete_account(
        db=db,
        user_id=str(current_user.id),
        password=data.password.get_secret_value(),
    )

    clear_auth_cookies(response)

    return {
        "message": "Your account has been scheduled for deletion. You can recover your account within 30 days by logging in. After 30 days, your account will be permanently deleted.",
    }

@router.post("/recovery/request")
def activate_account_request(
    user: AccountReActivationRequest, 
    response: Response, 
    background_tasks:BackgroundTasks,
    db: Session = Depends(get_db)
):
    email,raw_token=recovery_request(db, user.email)
    print(email,raw_token)
    background_tasks.add_task(
        send_recovery_mail,
        recipient=email,
        raw_token=raw_token
    )
    response.headers["Cache-Control"] = "no-store"
    return {
        "message": "An account recovery link has been sent to your registered email address. Please check your inbox.",
    }


@router.post("/recovery/confirm")
def activate_account_confirm(
    raw_token: VerifyActivationRequest, 
    db: Session = Depends(get_db)
):
    recovery_confirm(db, raw_token.token)

    return JSONResponse(
        content="Your account has been successfully recovered. You can now log in and continue using your account.",
        status_code=status.HTTP_200_OK,
    )


@router.post("/deactivate")
def deactivate_account_view(
    response: Response,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deactivate_account(db=db, user_id=current_user.id)
    clear_auth_cookies(response)
    return {
        "message": "Your account has been deactivated. You can reactivate it within 30 days by logging in. After 30 days, your account will be permanently deleted.",
    }


@router.post("/activate/request")
def activate_account_request(
    user: AccountReActivationRequest, 
    response: Response, 
    background_tasks:BackgroundTasks,
    db: Session = Depends(get_db)
):
    email,raw_token=activation_request(db, user.email)
    background_tasks.add_task(
        send_activation_mail,
        recipient=email,
        raw_token=raw_token
    )
    response.headers["Cache-Control"] = "no-store"
    return {
        "message": "An account activation link has been sent to your registered email address. Please check your inbox and follow the instructions to reactivate your account.",
    }


@router.post("/activate/confirm")
def activate_account_confirm(
    raw_token: VerifyActivationRequest, 
    db: Session = Depends(get_db)
):
    activation_confirm(db, raw_token.token)

    return JSONResponse(
        content="Your account has been successfully activated. Welcome back!",
        status_code=status.HTTP_200_OK,
    )
