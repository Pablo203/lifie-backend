import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ...utils.services import get_user_by_id, ResponseService
from ..services.user_profile_services import UserPreferencesService
import logging

logger = logging.getLogger('lifie_backend')

class UserPreferencesPut:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['PUT'])
    def update_user_profile_picture(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            data = json.loads(request.body)

            profile_pic_path = data.get('picture_path')

            user_preferences = UserPreferencesService(user).update_user_profile_picture(profile_pic_path)
        except json.JSONDecodeError:
            logger.error(f"Error in update_user_profile_picture: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in update_user_profile_picture: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
        return ResponseService().get_success_response('__RESPONSES__.SUCCESS.UPDATED.USER_PROFILE_PIC', { 'user_preferences': user_preferences })

@method_decorator(csrf_exempt, name='dispatch')
class UserPreferencesView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        user = get_user_by_id(request.user.id)
        user_preferences = UserPreferencesService(user).get_user_preferences()

        response_user_prefrences = user_preferences.preferences
        response_user_prefrences['profile_image_path'] = user_preferences.user_profile_picture_path
        response_user_prefrences['dark_theme_enabled'] = user_preferences.dark_theme_enabled

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.USER_PREFERENCES', [response_user_prefrences])

    def put(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            ALLOWED_LANGUAGES = ['pl', 'en']
            data = json.loads(request.body)
            
            if not data['language'] in ALLOWED_LANGUAGES:
                return Response({'detail': 'Wrong language id',}, status=500)

            user = get_user_by_id(request.user.id)

            UserPreferencesService(user).update_user_preferences(data)

            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.USER_PREFERENCES',}, status=200)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in UserPreferencesView put: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in UserPreferencesView put: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)