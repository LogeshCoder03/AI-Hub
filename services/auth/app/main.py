from fastapi import FastAPI
from database.db import create_tables
from fastapi.middleware.cors import CORSMiddleware
from core.config import settings
import uvicorn
from routes import auth
from models.user import User
from models.session import AuthSession

create_tables()

app = FastAPI(title="Auth Service", root_path_in_servers=settings.API_PREFIX)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=settings.ALLOW_CREDENTIALS,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_headers=settings.ALLOWED_HEADERS,
    allow_methods=settings.ALLOWED_HEADERS,
)


app.include_router(
    auth.router
)

if __name__ == "__main__":
    uvicorn.run("main:app", reload=True, port=3000, host="0.0.0.0")
