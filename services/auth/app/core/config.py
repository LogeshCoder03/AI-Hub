from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List
from fastapi_mail import ConnectionConfig

class Settings(BaseSettings):
    SECRET_KEY: str
    DEBUG: bool = False

    JWT_ALGORITHM: str
    JWT_ISSUER: str
    JWT_AUDIENCE: str
    DATABASE_URI: str

    ACCESS_TOKEN_EXPIRE_MINUTES: int
    REFRESH_TOKEN_EXPIRE_DAYS: int
    ACCESS_TOKEN_MAX_AGE: int
    REFRESH_TOKEN_MAX_AGE: int

    ACCESS_TOKEN_COOKIE: str
    REFRESH_TOKEN_COOKIE: str
    CSRF_TOKEN_COOKIE: str

    SESSION_MAX_LIFETIME_DAYS: int

    COOKIE_SECURE: bool
    COOKIE_HTTP_ONLY: bool
    COOKIE_SAME_SITE: str

    API_PREFIX: str
    FRONTEND_DOMAIN: str
    ALLOWED_ORIGINS: str = ""
    ALLOWED_HEADERS: str = ""
    ALLOW_CREDENTIALS: bool = False
    MAX_SESSION_RETENSION_HOURS:int
    CSRF_SECRET_KEY: str
    REDIS_URI:str
    CSRF_TOKEN_COOKIE: str
    CSRF_HEADER_NAME: str

    CSRF_TOKEN_MAX_AGE: int

    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str

    MAIL_SERVER: str
    MAIL_PORT: int

    MAIL_STARTTLS: bool
    MAIL_SSL_TLS: bool

    FRONTEND_URL: str

    @property
    def mail_config(self):
        return ConnectionConfig(
            MAIL_USERNAME=self.MAIL_USERNAME,
            MAIL_PASSWORD=self.MAIL_PASSWORD,
            MAIL_FROM=self.MAIL_FROM,
            MAIL_SERVER=self.MAIL_SERVER,
            MAIL_PORT=self.MAIL_PORT,
            MAIL_STARTTLS=self.MAIL_STARTTLS,
            MAIL_SSL_TLS=self.MAIL_SSL_TLS,
            USE_CREDENTIALS=True,
            VALIDATE_CERTS=True,
        )

    @field_validator("ALLOWED_ORIGINS")
    def allowed_hosts_validator(cls, v):
        allowed_origins: List[str] = v.split(",") if v else []
        return allowed_origins

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()
