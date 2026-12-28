from fastapi import APIRouter
from api.routes import rag,documents

api_router=APIRouter()

api_router.include_router(rag.router)
api_router.include_router(documents.router)