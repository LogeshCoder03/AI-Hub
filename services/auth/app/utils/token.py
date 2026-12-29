import jwt
from jwt.exceptions import InvalidTokenError
from typing import Literal
from datetime import datetime, timedelta, timezone
import uuid
from core.config import settings


def create_token(
    user_id: int,
    session_id: str,
    token_type: Literal["access", "refresh"],
    expires_delta: int,
) -> str:
    now = datetime.now(tz=timezone.utc).replace(tzinfo=None)
    payload = {
        "sub": str(user_id),
        "jti": str(uuid.uuid4()),
        "sid": session_id,
        "iat": now,
        "exp": now + expires_delta,
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
        "type": token_type,
    }

    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_access_token(user_id: int, session_id: str) -> str:
    token = create_token(
        user_id,
        session_id,
        token_type="access",
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return token


def create_refresh_token(
    user_id: int,
    session_id: str,
    expires_delta: timedelta | None = None,
) -> str:
    return create_token(
        user_id,
        session_id,
        "refresh",
        expires_delta=(
            expires_delta
            or timedelta(
                days=settings.REFRESH_TOKEN_EXPIRE_DAYS
            )
        ),    )


def verify_token(
    token: str, expected_type: Literal["access", "refresh"]
) -> dict[str, str | int]:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            settings.JWT_ALGORITHM,
            options={
                "require": [
                    "sub",
                    "jti",
                    "sid",
                    "iat",
                    "exp",
                    "iss",
                    "aud",
                    "type",
                ],
            },
            issuer=settings.JWT_ISSUER,
            audience=settings.JWT_AUDIENCE,
        )
        if payload["type"] != expected_type:
            return None
        return payload
    except InvalidTokenError as e:
        return None
