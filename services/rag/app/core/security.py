import jwt
from fastapi import Request, HTTPException, status
from core.config import settings


def get_current_user(request: Request):
    token = request.cookies.get(settings.ACCESS_TOKEN_COOKIE)

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Please log in to access this resource."
        )

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECREAT_KEY,
            algorithms=settings.JWT_ALGORITHM,
            issuer=settings.JWT_ISSUER,
            audience=settings.JWT_AUDIENCE,
        )
        user_id=payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Your authentication information is incomplete or invalid. Please log in again to continue."
            )

        return {"user_id": user_id}
    
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your authentication is no longer valid. Please log in again to continue."
        )
