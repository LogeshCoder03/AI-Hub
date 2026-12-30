from fastapi import (
    APIRouter,
    Request,
    Response,
    Depends,
    HTTPException,
    status
)
from dependencies import get_current_user,verify_csrf
from repository.session import (
    get_active_sessions,
    revoke_user_session,)
from schemas.session import SessionResponse
from sqlalchemy.orm import Session
from database.db import get_db
from utils.cookies import clear_auth_cookies
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/session", tags=["Auth"])


@router.get("", response_model=list[SessionResponse])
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
    "/{session_id}",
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
            detail="Your session is no longer valid. Please log in again to continue.",
        )
    if request.state.session_id == session_id:
        clear_auth_cookies(response)

    return {
        "message":"Your session has been successfully revoked.",

    }
