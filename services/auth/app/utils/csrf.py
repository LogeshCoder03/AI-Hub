import hmac
import hashlib
import secrets
import base64
from core.config import settings


def generate_csrf_token()->str:
    random_token=secrets.token_urlsafe(32)

    signature=hmac.new(
            settings.CSRF_SECRET_KEY.encode(),
            random_token.encode(),
            hashlib.sha256,
    ).digest()

    encoded_signature=base64.urlsafe_b64encode(
        signature
    ).decode().rstrip("=")

    return f"{random_token}.{encoded_signature}"

def verify_csrf_token(token:str)->bool:
    try:
        random_token,received_signature=token.split(".")

        expected_signature=hmac.new(
                        settings.CSRF_SECRET_KEY.encode(),
            random_token.encode(),
            hashlib.sha256
        ).digest()

        expected_signature=base64.urlsafe_b64decode(
            expected_signature
        ).decode().strip("=")

        return hmac.compare_digest(
            received_signature,
            expected_signature,
        )
    except (ValueError,AttributeError):
        return False