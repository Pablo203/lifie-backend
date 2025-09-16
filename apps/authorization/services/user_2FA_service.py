from django.contrib.auth.models import User

from ..models import User2FA, TwoFactorAuthorizationOption, OTP

import pyotp
from random import randint
import logging

logger = logging.getLogger('lifie_backend')

class User2FAService:
    def __init__(self, user: User) -> None:
        self.user = user

    def create_user_2FA(self) -> User2FA:
        logger.info(f'Create user 2FA for user {self.user}')
        return User2FA.objects.create(
            user=self.user
        )

    def get_user_2FA(self) -> User2FA:
        logger.info(f'Get user 2FA for user {self.user}')
        return User2FA.objects.get(user=self.user)
    
    def update_user_2FA(self, is_2FA_enabled: bool, option_2FA_id: str) -> User2FA:
        logger.info(f'Update user 2FA for user {self.user}')
        user_2fa = User2FA.objects.get(user=self.user)

        option_2FA = self.get_2FA_option(option_2FA_id)

        user_2fa.is_2FA_enabled = is_2FA_enabled
        user_2fa.option_2FA = option_2FA

        user_2fa.save()
        return user_2fa

    def get_2FA_option(self, option_2FA_id: str) -> TwoFactorAuthorizationOption:
        logger.info(f'Get 2FA option')
        return TwoFactorAuthorizationOption.objects.get(id=option_2FA_id)

    def generate_topt_secret(self) -> str:
        logger.info(f'Generate topt secret')
        user_2fa = User2FA.objects.get(user=self.user)
        if user_2fa.totp_secret:
            return user_2fa.totp_secret
        
        totp_secret = pyotp.random_base32()
        user_2fa.totp_secret = totp_secret
        user_2fa.save()
        return totp_secret

    def verify_code(self, code) -> bool:
        logger.info(f'Verify code')
        user_2fa = User2FA.objects.get(user=self.user)
        totp = pyotp.TOTP(user_2fa.totp_secret)
        return totp.verify(code)
    
    def create_otp(self, otp: str) -> OTP:
        logger.info(f'Create opt for user {self.user}')
        return OTP.objects.create(
            user=self.user,
            otp=otp
        )
    
    def delete_otp(self, otp: str) -> OTP:
        logger.info(f'Delete otp for user {self.user}')
        otp_object = OTP.objects.get(
            user=self.user,
            otp=otp
        )
        otp_object.delete()
    
    def verify_email_otp(self, otp: str) -> bool:
        logger.info(f'Verify email otp for user {self.user}')
        try:
            user_otp_object = OTP.objects.get(user=self.user, otp=otp)
            return user_otp_object.is_valid()
        except OTP.DoesNotExist:
            return False
    
    @staticmethod
    def get_2FA_options() -> list[TwoFactorAuthorizationOption]:
        logger.info('Get 2FA options')
        return TwoFactorAuthorizationOption.objects.all()
    
    @staticmethod
    def generate_otp():
        logger.info('Generate otp')
        return str(randint(1, 999999)).zfill(6)