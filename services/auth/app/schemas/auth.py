from pydantic import BaseModel,SecretStr,Field,EmailStr


class UserRegisterRequest(BaseModel):
    username:str
    email:str
    password:str

class UserLoginRequest(BaseModel):
    username:str
    password:str


class DeleteAccountRequest(BaseModel):
    password: SecretStr = Field(
        min_length=1,
        max_length=128,
    )

class AccountReActivationRequest(BaseModel):
    email: EmailStr

class VerifyActivationRequest(BaseModel):
    token: str = Field(
        min_length=32,
        max_length=256,
    )
