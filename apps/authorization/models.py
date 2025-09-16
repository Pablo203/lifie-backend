from django.db import models
from django.contrib.auth.models import User
from django.utils.timezone import now, timedelta
import uuid
from ..utils.services import CryptoService

class UserInformation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    referral_link = models.CharField(max_length=50, default='')
    encrypted_email = models.TextField(default='')

    @property
    def email(self):
        return CryptoService().decrypt_data(self.encrypted_email)
    
    @email.setter
    def email(self, value):
        self.encrypted_email = CryptoService().encrypt_data(value)


class EmailVerificationToken(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=750)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def is_valid(self):
        return now() < self.expires_at

class PasswordResetToken(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=750)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def is_valid(self):
        return now() < self.expires_at
    
class OTP(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid(self):
        return now() < self.created_at + timedelta(minutes=5)
    
class TwoFactorAuthorizationOption(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=100)

    def __str__(self) -> str:
        return self.name
    
class User2FA(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    is_2FA_enabled = models.BooleanField(default=False)
    option_2FA = models.ForeignKey(TwoFactorAuthorizationOption, null=True, default=None, on_delete=models.SET_NULL)
    totp_secret = models.CharField(max_length=32, blank=True, null=True)

    def __str__(self) -> str:
        return f'{self.user.username} - {self.option_2FA}'