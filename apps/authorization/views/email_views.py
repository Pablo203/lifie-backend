from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator

from rest_framework import status
from rest_framework.decorators import api_view, renderer_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response

from ..services.token_service import TokenService
from ..services.user_2FA_service import User2FAService
from ..services.user_service import GetUserService, UserService

from ...finances_manager.services.account_services import FinanceAccountService
from ...finances_manager.services.category_services import FinanceCategoryService
from ...finances_manager.services.user_preferences_services import FinanceUserPreferencesService

from ...user_profile.services.user_profile_services import UserPreferencesService
from ...user_profile.models import UserPreferences
import logging

logger = logging.getLogger('lifie_backend')

class EmailViews:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    @renderer_classes([JSONRenderer])
    @permission_classes([AllowAny])
    def verify_email(request, uidb64, token):
        logger.info(f"User {request.user} accessed {request.path}")
        TOKEN_SERVICE = TokenService(token)
        if TOKEN_SERVICE.validate_email_verification_token() is None:
                return Response({'error': '__RESPONSES__.ERRORS.AUTHORIZATION.INVALID_OR_EXPIRED_TOKEN'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = GetUserService().get_user_by_uid(uidb64)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            user = None

        if user is not None and default_token_generator.check_token(user, token):
            try:
                user_prefrences = UserPreferencesService(user).get_user_preferences()
                if (len(user_prefrences)):
                    return Response({'message': '__RESPONSES__.SUCCESS.AUTHORIZATION.EMAIL_VERIFIED'})
            except UserPreferences.DoesNotExist as ex:
                logger.error(f"Error in verify_email: {str(ex)}")
                pass
            UserService(user).activate_user()
            language = request.GET.get('lang')
            UserPreferencesService(user).create_user_preferences(language)
            User2FAService(user).create_user_2FA()
            account = FinanceAccountService(user).create_account_for_new_user(language)
            categories = FinanceCategoryService(user).create_categories_for_new_user(language)
            FinanceUserPreferencesService(user).create_user_preferences(account, categories[0])
            TOKEN_SERVICE.delete_email_verification_token()
            return Response({'message': '__RESPONSES__.SUCCESS.AUTHORIZATION.EMAIL_VERIFIED'})
        else:
            return Response({'errorMessage': '__RESPONSES__.ERRORS.AUTHORIZATION.INVALID_VERIFICATION_LINK'})