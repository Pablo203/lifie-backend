import json
import re

from django.contrib.auth.models import User

from django.http import HttpRequest

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.tokens import AccessToken

from ..services.email_service import EmailService
from ..services.token_service import TokenService
from ..services.user_service import GetUserService, UserService
import logging

logger = logging.getLogger('lifie_backend')

class PasswordViews:
    def __init__(self) -> None:
        pass
    
    @staticmethod
    @api_view(['POST'])
    def change_password(request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        data = json.loads(request.body.decode("utf-8"))

        user_id = request.user.id
        user = GetUserService().get_user_by_id(user_id)
        if user.check_password(data.get('currentPassword')):
            if data.get('newPassword') == data.get('newPasswordRepeat'):
                UserService(user).change_user_password(data.get('newPassword'))
                return Response({'message': '__RESPONSES__.SUCCESS.AUTHORIZATION.PASSWORD_CHANGED_SUCCESSFULLY', 'status': 'success'}, status=200)
            else:
                return Response({'message': '__RESPONSES__.ERRORS.AUTHORIZATION.NEW_PASSWORD_DOESNT_MATCH', 'status': 'error'}, status=400)
        else:
            return Response({'message': '__RESPONSES__.ERRORS.AUTHORIZATION.GIVEN_PASSWORD_INCORRECT', 'status': 'error'}, status=400)
        
class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    def post(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.data
        email = request_data.get('email')
        lang = request_data.get('lang')
        timezone = request_data.get('timezone')

        if not email:
            return Response({'error': '__RESPONSES__.ERRORS.REQUIRED.EMAIL'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user = GetUserService().get_user_by_email(email)
        except User.DoesNotExist as ex:
            logger.error(f"Error in PasswordResetRequestView post: {str(ex)}")
            return Response({'error': '__RESPONSES__.ERRORS.AUTHORIZATION.WRONG_EMAIL'}, status=status.HTTP_400_BAD_REQUEST)

        EmailService.send_password_reset_email(user, email, lang, timezone)
        
        return Response({'message': '__RESPONSES__.SUCCESS.AUTHORIZATION.PASSWORD_RESET_EMAIL_SENT'}, status=status.HTTP_200_OK)

class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    def post(self, request, token):
        logger.info(f"User {request.user} accessed {request.path}")
        TOKEN_SERVICE = TokenService(token)
        if TOKEN_SERVICE.validate_password_reset_token() is None:
            return Response({'error': '__RESPONSES__.ERRORS.AUTHORIZATION.INVALID_OR_EXPIRED_TOKEN'}, status=status.HTTP_400_BAD_REQUEST)

        password = request.data.get('password')
        if not password:
            return Response({'error': '__RESPONSES__.ERRORS.REQUIRED.PASSWORD'}, status=status.HTTP_400_BAD_REQUEST)

        if len(password) < 8:
            raise Response({"error": "__RESPONSES__.ERRORS.AUTHORIZATION.PASSWORD_TOO_SHORT"})
        if len(password) > 128:
            raise Response({"error": "__RESPONSES__.ERRORS.AUTHORIZATION.PASSWORD_TOO_LONG"})
        
        pattern = re.compile(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*\W)[A-Za-z\d\W]{8,128}$')
        if not pattern.match(password):
            raise Response({"error": "__RESPONSES__.ERRORS.AUTHORIZATION.PASSWORD_DOES_NOT_MEET_REQUIREMENTS"})
        try:
            user_id = AccessToken(token).get('user_id')
            user = GetUserService().get_user_by_id(user_id)
        except Exception as ex:
            logger.error(f"Error in PasswordResetConfirmView post: {str(ex)}")
            return Response({'error': '__RESPONSES__.ERRORS.AUTHORIZATION.INVALID_OR_EXPIRED_TOKEN'}, status=status.HTTP_400_BAD_REQUEST)

        UserService(user).change_user_password(password)
        TOKEN_SERVICE.delete_password_reset_token()

        return Response({'success': '__RESPONSES__.SUCCESS.AUTHORIZATION.PASSWORD_RESETED_SUCCESSFULLY'}, status=status.HTTP_200_OK)