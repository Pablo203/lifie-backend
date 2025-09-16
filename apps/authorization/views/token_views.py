from rest_framework.decorators import api_view, renderer_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response

from django.http import HttpRequest

from ..services.token_service import TokenService
import logging

logger = logging.getLogger('lifie_backend')

class TokenViews:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    @renderer_classes([JSONRenderer])
    @permission_classes([AllowAny])
    def check_verify_email_token(request: HttpRequest, token):
        logger.info(f"User {request.user} accessed {request.path}")
        verify_email_token = TokenService(token).validate_email_verification_token()
        if verify_email_token is None:
            return Response({'error': '__RESPONSES__.ERRORS.AUTHORIZATION.INVALID_OR_EXPIRED_TOKEN'}, status=400)
        return Response({'message': '__RESPONSES__.SUCCESS.AUTHORIZATION.TOKEN_VALID'}, status=200)
    
    @staticmethod
    @api_view(['GET'])
    @renderer_classes([JSONRenderer])
    @permission_classes([AllowAny])
    def check_password_reset_token(request: HttpRequest, token):
        logger.info(f"User {request.user} accessed {request.path}")
        reset_token = TokenService(token).validate_password_reset_token()
        if reset_token is None:
            return Response({'error': '__RESPONSES__.ERRORS.AUTHORIZATION.INVALID_OR_EXPIRED_TOKEN'}, status=400)
        return Response({'message': '__RESPONSES__.SUCCESS.AUTHORIZATION.TOKEN_VALID'}, status=200)