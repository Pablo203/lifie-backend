from django.contrib import admin
from .models import EmailVerificationToken, PasswordResetToken, TwoFactorAuthorizationOption, User2FA, OTP, UserInformation

# Register your models here.
admin.site.register(UserInformation)
admin.site.register(EmailVerificationToken)
admin.site.register(PasswordResetToken)
admin.site.register(TwoFactorAuthorizationOption)
admin.site.register(User2FA)
admin.site.register(OTP)