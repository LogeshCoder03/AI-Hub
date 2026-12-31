from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List
from pathlib import Path

class Settings(BaseSettings):
    SECRET_KEY: str
    DEBUG: bool=False
    API_PREFIX:str
    FRONTEND_DOMAIN:str
    ALLOWED_ORIGINS:str=""
    ALLOWED_HEADERS:str=""
    EMBEDDING_MODEL:str
    RERANKER_MODEL:str
    PERSISTENT_DIRECTORY:str
    UPLOAD_DIRNAME:str=""
    LLM_MODEL:str
    BASE_DIR:Path=Path(__file__).resolve().parent.parent.parent
    ACCESS_TOKEN_COOKIE:str
    JWT_SECREAT_KEY:str
    JWT_ALGORITHM:str
    JWT_ISSUER:str
    JWT_AUDIENCE:str

    @property
    def UPLOAD_DIR(self)->Path:
        return self.BASE_DIR/self.UPLOAD_DIRNAME

    @field_validator("ALLOWED_ORIGINS")
    def allowed_hosts_validator(cls, v):
        allowed_origins:List[str] = v.split(",") if v else []
        return allowed_origins

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

settings=Settings()