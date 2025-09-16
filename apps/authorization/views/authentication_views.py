from datetime import datetime, timedelta
import json
import re

from django.contrib.auth import authenticate
from django.contrib.auth.models import User

from django.http import HttpRequest

from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.tokens import RefreshToken

from ..services.user_2FA_service import User2FAService
from ..services.user_service import GetUserService, UserService
from ..services.email_service import EmailService
import logging

logger = logging.getLogger('lifie_backend')

class UserLoginView(APIView):
    permission_classes = [AllowAny]
    def post(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        data = json.loads(request.body.decode('utf-8'))

        username = data.get('username')
        password = data.get('password')
        otp = data.get('otp', None)

        user = authenticate(request, username=username, password=password)

        if user is None:
            return Response({'error': '__COMPONENTS__.LOGIN.INVALID_CREDENTIALS'}, status=401)
        
        user_2fa_service = User2FAService(user)
        user_2fa = user_2fa_service.get_user_2FA()

        if user_2fa.is_2FA_enabled:
            if user_2fa.option_2FA is not None:
                if user_2fa.option_2FA.name == '__COMPONENTS__.USER_PROFILE.TOPT_METHOD':
                    if not otp:
                        return Response({'message': 'OTP required', 'method': 'TOPT'}, status=202)
                    
                    if not user_2fa_service.verify_code(otp):
                        return Response({'error': '__COMPONENTS__.LOGIN.INVALID_OTP'}, status=400)
                
                if user_2fa.option_2FA.name == 'Email':
                    if not otp:
                        otp_code = User2FAService.generate_otp()
                        user_2fa_service.create_otp(otp_code)
                        EmailService.send_otp_token_email(user, otp_code, 'pl')
                        return Response({'message': 'OTP required', 'method': 'Email'}, status=202)
                    
                    if not user_2fa_service.verify_email_otp(otp):
                        return Response({'error': '__COMPONENTS__.LOGIN.INVALID_OTP'}, status=400)
                    user_2fa_service.delete_otp(otp)
        
        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        UserService(user).log_last_login_time()

        return Response({
            'username': user.username,
            'access': str(access),
            'refresh': str(refresh),
            'access_token_expiry': (datetime.now() + timedelta(days=1)).isoformat(),
            'refresh_token_expiries': (datetime.now() + timedelta(days=30)).isoformat()
        }, status=200)


class UserRegistrationView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    def post(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = json.loads(request.body.decode('utf-8'))

        username = request_data.get('username')
        email = request_data.get('email')
        password = request_data.get('password')
        password2 = request_data.get('password2')
        lang = request_data.get('lang')
        timezone = request_data.get('timezone')
        referral_link = request_data.get('referralLink')

        if not username:
            return Response({'error': '__RESPONSES__.REQUIRED.USERNAME'}, status=400)
        if not email:
            return Response({'error': '__RESPONSES__.REQUIRED.EMAIL'}, status=400)
        if not password or not password2:
            return Response({'error': '__RESPONSES__.REQUIRED.PASSWORD'}, status=400)
        
        try:
            email_user = GetUserService().get_user_by_email(email)
            if email_user:
                return Response({'error': '__RESPONSES__.ERRORS.AUTHORIZATION.EMAIL_ALREADY_USED'} ,status=400)
        except User.DoesNotExist as ex:
            logger.info(f"User don't exist in UserRegistrationView post: {str(ex)}")
            pass

        if len(password) < 8:
            return Response({'error': '__RESPONSES__.ERRORS.AUTHORIZATION.PASSWORD_TOO_SHORT'}, status=400)
        
        if len(password) > 128:
            return Response({'error': '__RESPONSES__.ERRORS.AUTHORIZATION.PASSWORD_TOO_LONG'}, status=400)
        
        if password != password2:
            return Response({'error': '__RESPONSES__.ERRORS.AUTHORIZATION.PASSWORDS_DOESNT_MATCH'}, status=400)

        password_pattern = re.compile(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*\W)[A-Za-z\d\W]{8,128}$')
        username_pattern = re.compile(r'^[a-zA-Z0-9_@+.\-]{1,150}$')

        if not password_pattern.match(password):
            return Response({'error': '__RESPONSES__.ERRORS.AUTHORIZATION.PASSWORD_DOES_NOT_MEET_REQUIREMENTS'}, status=400)
        
        if not username_pattern.match(username):
            return Response({'error': '__RESPONSES__.ERRORS.AUTHORIZATION.USERNAME_DOES_NOT_MEET_REQUIREMENTS'}, status=400)

        
        UserService.create_user(username, email, password, lang, referral_link, timezone)

        return Response({'message'}, status=200)