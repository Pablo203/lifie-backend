from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.template.loader import render_to_string
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.models import User

from kombu.exceptions import OperationalError

from rest_framework_simplejwt.tokens import RefreshToken
from lifie_backend.settings import EMAIL_HOST_USER, URL
from ..translations import email_translations
from ..models import EmailVerificationToken, PasswordResetToken, UserInformation
from datetime import datetime
from django.utils.timezone import localtime, now, timedelta
from pytz import timezone

from ...utils.tasks import send_email_task
import logging

logger = logging.getLogger('lifie_backend')

class EmailService:
    def __init__(self) -> None:
        pass

    @staticmethod
    def send_verification_email(user: User, lang: str, expiry_time: datetime):
        logger.info(f'Send verification email for user {user}')
        email_translation = email_translations.get(lang, email_translations['pl'])

        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        template_name = f'email_verification_template_{lang}.html'

        EmailVerificationToken.objects.create(
            user=user,
            token=token,
            expires_at=expiry_time
        )
        
        user_information = UserInformation.objects.get(user=user)

        EMAIL_SUBJECT = email_translation['verification_email_subject']
        FALLBACK_EMAIL_BODY = f'Hi { user.username }, Please click the link below to verify your email: https://{ URL }/verify-email/{ uid }/{ token }  Thank you!'
        EMAIL_BODY = render_to_string(template_name, {
            'user': user,
            'domain': URL,
            'uid': uid,
            'token': token,
        })
        try:
            send_email_task.delay(
                EMAIL_SUBJECT,
                FALLBACK_EMAIL_BODY,
                EMAIL_HOST_USER,
                [user_information.email],
                html_message=EMAIL_BODY
            )
        except OperationalError:
            logger.error(f'Redis is down. Task submission failed for user {user}')

    @staticmethod
    def send_password_reset_email(user: User, email: str, lang: str, user_timezone: str='UTC'):
        logger.info(f'Send password reset email for user {user}')
        email_translation = email_translations.get(lang, email_translations['pl'])

        token = RefreshToken.for_user(user).access_token
        reset_url = f'{URL}/password-reset-confirm/{token}'
        template_name = f'password_reset_template_{lang}.html'

        time_of_expiration = localtime(now() + timedelta(minutes=10), timezone(user_timezone))

        PasswordResetToken.objects.create(
            user=user,
            token=token,
            expires_at=time_of_expiration
        )

        EMAIL_SUBJECT = email_translation['password_reset_email_subject']
        FALLBACK_EMAIL_BODY = f'Use this link to reset your password: {reset_url}'
        EMAIL_BODY = render_to_string(template_name, {
            "reset_url": reset_url
        })

        try:
            send_email_task.delay(
                EMAIL_SUBJECT,
                FALLBACK_EMAIL_BODY,
                EMAIL_HOST_USER,
                [email],
                html_message=EMAIL_BODY
            )
        except OperationalError:
            logger.error(f'Redis is down. Task submission failed for user {user}')

    @staticmethod
    def send_otp_token_email(user: User, otp: str, lang: str):
        logger.info(f'Send otp token email for user {user}')
        email_translation = email_translations.get(lang, email_translations['pl'])

        template_name = f'email_otp_template_{lang}.html'
        
        user_information = UserInformation.objects.get(user=user)

        EMAIL_SUBJECT = email_translation['email_otp_email_subject']
        FALLBACK_EMAIL_BODY = f'Your verification code is: {otp}'
        EMAIL_BODY = render_to_string(template_name, {
            "otp": otp
        })

        try:
            send_email_task.delay(
                EMAIL_SUBJECT,
                FALLBACK_EMAIL_BODY,
                EMAIL_HOST_USER,
                [user_information.email],
                html_message=EMAIL_BODY
            )
        except OperationalError:
            logger.error('Redis is down. Task submission failed')