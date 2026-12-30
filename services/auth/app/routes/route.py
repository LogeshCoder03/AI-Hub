from fastapi import (
    APIRouter,
)
from routes.routers import auth,account,password,session,verification

router = APIRouter(prefix="/auth", tags=["Auth"])

router.include_router(auth.router)
router.include_router(account.router)
router.include_router(password.router)
router.include_router(session.router)
router.include_router(verification.router)