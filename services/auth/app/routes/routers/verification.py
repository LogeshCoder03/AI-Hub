from fastapi import (
    APIRouter,
    Depends,
    BackgroundTasks,
    Response,
    status,
    HTTPException
)
from models.user import User
from database.db import get_db
from sqlalchemy.orm import Session
from services.email_verification import (
                                        verify_user_email,
                                         issue_verification_token)
from schemas.email_verification import (
    VerifyEmailRequest,
    ResendVerificationRequest
)
from services.email_service import send_verification_email
from fastapi.responses import JSONResponse

router = APIRouter(prefix="", tags=["Auth"])

@router.post("/verify-email")
def verify_mail(
    data: VerifyEmailRequest,
    db: Session = Depends(get_db),
):
    verify_user_email(db=db,raw_token=data.token)

    return JSONResponse(
        content="Your email address has been successfully verified. You can now log in to your account.",
        status_code=status.HTTP_200_OK
    )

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
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="We couldn't find an account associated with the provided information.",
        )

    if  user.is_verified:
        raise HTTPException(
            detail="Your email address is already verified. No further verification is required.",
            status_code=status.HTTP_409_CONFLICT
        )

    token = issue_verification_token(db, str(user.id))
    if token:
        background_tasks.add_task(
            send_verification_email,
            user.email,
            token,
        )
    response.headers["Cache-Control"] = "no-store"

    return {
        "message":"A new verification link has been sent to your registered email address. Please check your inbox.",
    }