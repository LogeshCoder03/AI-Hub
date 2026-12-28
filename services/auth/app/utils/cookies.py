from core.config import settings
from fastapi import Response


def set_auth_cookie(response: Response, access_token: str, refresh_token: str):
    response.set_cookie(
        key=settings.ACCESS_TOKEN_COOKIE,
        value=access_token,
        max_age=settings.ACCESS_TOKEN_MAX_AGE,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAME_SITE,
        path="/",
    )
    response.set_cookie(
        key=settings.REFRESH_TOKEN_COOKIE,
        value=refresh_token,
        max_age=settings.REFRESH_TOKEN_MAX_AGE,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAME_SITE,
        path="/auth/refresh",
    )


def clear_auth_cookies(response: Response):

    response.delete_cookie(
        key=settings.ACCESS_TOKEN_COOKIE,
        path="/",
        secure=settings.COOKIE_SECURE,
        httponly=True,
        samesite=settings.COOKIE_SAME_SITE,
    )

    response.delete_cookie(
        key=settings.REFRESH_TOKEN_COOKIE,
        path="/auth/refresh",
        secure=settings.COOKIE_SECURE,
        httponly=True,
        samesite=settings.COOKIE_SAME_SITE,
    )

    response.delete_cookie(
        key=settings.CSRF_TOKEN_COOKIE,
        path="/",
        secure=settings.COOKIE_SECURE,
        httponly=False,
        samesite=settings.COOKIE_SAME_SITE,
    )


def set_csrf_cookie(response: Response, csrf_token: str):
    response.set_cookie(
        key=settings.CSRF_TOKEN_COOKIE,
        value=csrf_token,
        max_age=settings.CSRF_TOKEN_MAX_AGE,
        httponly=False,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAME_SITE,
        path="/",
    )
