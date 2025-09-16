import json

from django.http import HttpRequest

from django.contrib.auth.models import User
from rest_framework.decorators import api_view, renderer_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response

from ..services.user_service import GetUserService, UserService
import logging

logger = logging.getLogger('lifie_backend')

class UserViews:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['POST'])
    @renderer_classes([JSONRenderer])
    def delete_user(request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        data = json.loads(request.body.decode("utf-8"))

        user = GetUserService().get_user_by_id(request.user.id)
        if data.get('username') != user.username:
            return Response({'message': '__ACTION_TEXT__.USER_PROFILE.USERNAME_DONT_MATCH'}, status=400)

        UserService(user).delete_user()
        return Response({'detail': '__RESPONSES__.SUCCESS.DELETED.USER'})
    
    @staticmethod
    @api_view(['GET'])
    @renderer_classes([JSONRenderer])
    @permission_classes([AllowAny])
    def check_username(request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = GetUserService().get_user_by_username(request.GET.get('username'))
        except User.DoesNotExist as ex:
            logger.error(f"Error in check_username: {str(ex)}")
            user = None
        return Response({'is_available': user is None}, status=200)
