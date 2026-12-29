from pydantic import BaseModel, Field, ConfigDict, SecretStr, model_validator

class ResetPasswordRequest(BaseModel):
    model_config=ConfigDict(
        str_strip_whitespace=False
    )

    token:str= Field(min_length=32, max_length=256)
    new_password:SecretStr=Field(
        min_length=12,
        max_length=128,
    )
    confirm_password: SecretStr

    @model_validator(mode="after")
    def validate_passwords(self):
        if self.new_password.get_secret_value() != self.confirm_password.get_secret_value():
            raise ValueError("Passwords do not match")

        return self