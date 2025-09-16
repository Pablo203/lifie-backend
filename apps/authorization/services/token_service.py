from ..models import EmailVerificationToken, PasswordResetToken
from typing import Union
import logging

logger = logging.getLogger('lifie_backend')

class TokenService:
    def __init__(self, token: str) -> None:
        self.token = token

    def validate_email_verification_token(self) -> Union[str, None]:
        logger.info('Validate email verification token')
        try:
            email_verification_token = EmailVerificationToken.objects.get(token=self.token)
        except EmailVerificationToken.DoesNotExist:
            return None
        
        if not email_verification_token.is_valid():
            return None
        
        return email_verification_token

    def delete_email_verification_token(self) -> None:
        logger.info('Delete email verification token')
        try:
            email_verification_token = EmailVerificationToken.objects.get(token=self.token)
        except EmailVerificationToken.DoesNotExist:
            return None
        email_verification_token.delete()

    def validate_password_reset_token(self) -> Union[str, None]:
        logger.info('Validate password reset token')
        try:
            reset_token = PasswordResetToken.objects.get(token=self.token)
        except PasswordResetToken.DoesNotExist:
            return None
        
        if not reset_token.is_valid():
            return None
        
        return reset_token

    def delete_password_reset_token(self) -> None:
        logger.info('Delete password reset token')
        try:
            reset_token = PasswordResetToken.objects.get(token=self.token)
        except PasswordResetToken.DoesNotExist:
            return None
        reset_token.delete()

    @staticmethod
    def get_all_email_verification_tokens() -> list[EmailVerificationToken]:
        logger.info('Get all email verification tokens')
        return EmailVerificationToken.objects.all()
    
    @staticmethod
    def get_all_password_reset_tokens() -> list[PasswordResetToken]:
        logger.info('Get all password reset tokens')
        return PasswordResetToken.objects.all()