from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views.authentication_views import UserLoginView, UserRegistrationView
from .views.email_views import EmailViews
from .views.password_views import PasswordViews, PasswordResetConfirmView, PasswordResetRequestView
from .views.token_views import TokenViews
from .views.user_2FA_views import User2FAView, TOPTView, get_2FA_methods
from .views.user_views import UserViews

urlpatterns = [
    path('token/', UserLoginView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('register/', UserRegistrationView.as_view(), name='user-register'),
    path('verify-email/<uidb64>/<token>/', EmailViews.verify_email, name='verify-email'),
    path('check-verify-email-token/<str:token>/', TokenViews.check_verify_email_token, name='check-verify-email-token'),
    path('password-reset/', PasswordResetRequestView.as_view(), name='password-reset'),
    path('password-reset-confirm/<str:token>/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('check-password-reset-token/<str:token>/', TokenViews.check_password_reset_token, name='check-password-reset-token'),
    path('check-username/', UserViews.check_username, name='check-username'),
    path('change-password/', PasswordViews.change_password, name='change-password'),
    path('delete-user/',  UserViews.delete_user, name='delete_user'),
    path('user-2fa/', User2FAView.as_view(), name='user-2fa'),
    path('topt/', TOPTView.as_view(), name='topt'),
    path('send-technical-pause-email/', EmailViews.send_technical_pause_email, name='send-technical-pause-email'),

    path('dropdowns/options-2fa/', get_2FA_methods, name='get-2fa-options')
]