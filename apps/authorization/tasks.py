from celery import shared_task
from celery.schedules import crontab

from lifie_backend.celery import app
from django.utils.timezone import now

from .models import EmailVerificationToken, PasswordResetToken
from .services.token_service import TokenService
from django.contrib.auth.models import User
import logging

logger = logging.getLogger('lifie_backend')

@shared_task
def delete_expired_email_tokens() -> None:
    logger.info('delete_expired_email_tokens task')
    try:
        email_verification_tokens = TokenService.get_all_email_verification_tokens()
    except EmailVerificationToken.DoesNotExist:
        logger.info('No EmailVerificationTokens')
        return
    
    now_time = now()
    deleted_count = 0

    for email_veification_token in email_verification_tokens:
        logger.info(f'Checking token {email_veification_token.id} - expires_at: {email_veification_token.expires_at}, now: {now_time}')
        if not email_veification_token.is_valid():
            logger.info(f'Deleting expired token {email_veification_token.id}')
            email_veification_token.user.delete()
            email_veification_token.delete()
            deleted_count += 1
    
    logger.info(f'Deleted {deleted_count} expired tokens')

@shared_task
def delete_expired_password_tokens() -> None:
    logger.info('delete_expired_password_tokens task')
    try:
        password_reset_tokens = TokenService.get_all_password_reset_tokens()
    except PasswordResetToken.DoesNotExist:
        logger.info('No PasswordResetTokens')
        return

    now_time = now()
    deleted_count = 0

    for password_reset_token in password_reset_tokens:
        logger.info(f'Checking token {password_reset_token.id} - expires_at: {password_reset_token.expires_at}, now: {now_time}')

        if not password_reset_token.is_valid():
            logger.info(f'Deleting expired token {password_reset_token.id}')
            password_reset_token.delete()
            deleted_count += 1

    logger.info(f'Deleted {deleted_count} expired tokens')

@shared_task
def delete_not_activated_users() -> None:
    logger.info('delete_not_activated_users task')
    try:
        users = User.objects.filter(is_active=False)
    except User.DoesNotExist:
        logger.info('No not activated Users')
        return
    
    for user in users:
        try:
            EmailVerificationToken.objects.get(user=user)
        except EmailVerificationToken.DoesNotExist:
            logger.info(f'Deleting user {user}')
            user.delete()

app.conf.beat_schedule = {
    'delete-expired-email-tokens': {
        'task': 'apps.authorization.tasks.delete_expired_email_tokens',
        'schedule': crontab(minute='0', hour='0')
    },
    'delete-expired-passwords-tokens': {
        'task': 'apps.authorization.tasks.delete_expired_password_tokens',
        'schedule': crontab(minute='0', hour='0')
    },
    'delete-not-activated-users': {
        'task': 'apps.authorization.tasks.delete_not_activated_users',
        'schedult': crontab(minute='0', hour='0')
    }
}