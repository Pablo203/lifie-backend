from celery import shared_task
from celery.schedules import crontab

from lifie_backend.celery import app

from .models import EmailVerificationToken, PasswordResetToken
from .services.token_service import TokenService

@shared_task
def delete_expired_email_tokens() -> None:
    try:
        email_verification_tokens = TokenService.get_all_email_verification_tokens()
    except EmailVerificationToken.DoesNotExist:
        return

    for email_veification_token in email_verification_tokens:
        if not email_veification_token.is_valid():
            email_veification_token.delete()

@shared_task
def delete_expired_password_tokens() -> None:
    try:
        password_reset_tokens = TokenService.get_all_password_reset_tokens()
    except PasswordResetToken.DoesNotExist:
        return

    for password_reset_token in password_reset_tokens:
        if not password_reset_token.is_valid():
            password_reset_token.delete()

app.conf.beat_schedule = {
    'delete-expired-email-tokens': {
        'task': 'apps.authorization.tasks.delete_expired_email_tokens',
        'schedule': crontab(minute='0', hour='0')
    },
    'delete-expired-passwords-tokens': {
        'task': 'apps.authorization.tasks.delete_expired_password_tokens',
        'schedule': crontab(minute='0', hour='0')
    },
}