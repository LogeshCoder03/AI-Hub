from fastapi_mail import FastMail, MessageSchema, MessageType
from pydantic import EmailStr

from core.config import settings


async def send_verification_email(
    recipient: str,
    raw_token: str,
):
    verification_url = f"{settings.FRONTEND_URL}/verify-email" f"?token={raw_token}"

    message = MessageSchema(
        subject="Verify your email address",
        recipients=[recipient],
        body=f"""
        <html>
            <body>
                <h2>Verify your email</h2>

                <p>Thanks for registering!</p>

                <p>Click below to verify your email address.</p>

                <a href="{verification_url}">
                    Verify Email
                </a>

                <p>This link expires in 24 hours.</p>
            </body>
        </html>
        """,
        subtype=MessageType.html,
    )

    mailer = FastMail(settings.mail_config)

    await mailer.send_message(message)


async def send_password_reset_email(
    recipient: str,
    reset_token: str,
):
    reset_url = f"{settings.FRONTEND_URL}/reset-password" f"?token={reset_token}"

    message = MessageSchema(
        subject="Reset your password",
        recipients=[recipient],
        body=f"""
        <html>
            <body>
                <h2>Password Reset</h2>

                <p>We received a request to reset your password.</p>

                <p>
                    <a href="{reset_url}">
                        Reset My Password
                    </a>
                </p>

                <p>This link expires in 15 minutes.</p>

                <p>If you didn't request this, ignore this email.</p>
            </body>
        </html>
        """,
        subtype=MessageType.html,
    )

    mailer = FastMail(settings.mail_config)

    await mailer.send_message(message)


async def send_activation_mail(
    recipient: str,
    raw_token: str,
):
    activation_url = f"{settings.FRONTEND_URL}/account/recover" f"?token={raw_token}"
    message = MessageSchema(
        subject="Account Activation",
        recipients=[recipient],
        body=f"""
<body>

    <h2>Account Activation</h2>

    <p>Hello,</p>

    <p>
        Your account is currently deactivated.
        We received a request to reactivate your account.
    </p>

    <p>Click the link below to activate your account:</p>

    <a href="{activation_url}">Activate My Account</a>

    <p>
        This activation link is valid for 24 hours
        and can only be used once.
    </p>

    <p>
        If you did not request this action, you can safely ignore this email.
    </p>

    <p>Thank you,<br>Support Team</p>

</body>
        """,
        subtype=MessageType.html,
    )

    mailer = FastMail(settings.mail_config)

    await mailer.send_message(message)


async def send_recovery_mail(
    recipient: str,
    raw_token: str,
):
    recovery_url = f"{settings.FRONTEND_DOMAIN}" f"?token={raw_token}"
    message = MessageSchema(
        recipients=[recipient],
        subject="Account Recovery",
        body=f"""
<h2>Account Recovery</h2>

<p>You requested to recover your account.</p>

<p>
    Click the button below to restore your account.
</p>

<a href="{ recovery_url }">
    Recover My Account
</a>

<p>This link expires in 24 hours.</p>

<p>If you didn't request this, ignore this email.</p>
        """,
        subtype=MessageType.html,
    )
    mailer = FastMail(settings.mail_config)
    await mailer.send_message(message)
