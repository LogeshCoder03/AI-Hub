from pydantic import BaseModel, Field,EmailStr


class VerifyEmailRequest(BaseModel):
    token: str = Field(
        min_length=32,
        max_length=256,
    )


class ResendVerificationRequest(BaseModel):
    email: EmailStr