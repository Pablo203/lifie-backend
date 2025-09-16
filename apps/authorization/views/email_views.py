import json

from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator

from django.template.loader import render_to_string

from django.http import HttpRequest

from rest_framework import status
from rest_framework.decorators import api_view, renderer_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response

from ..services.token_service import TokenService
from ..services.user_2FA_service import User2FAService
from ..services.user_service import GetUserService, UserService

from ..models import UserInformation

from ...finances_manager.services.account_services import FinanceAccountService
from ...finances_manager.services.category_services import FinanceCategoryService
from ...finances_manager.services.user_preferences_services import FinanceUserPreferencesService

from ...car.services.user_preferences_services import CarUserPreferencesService

from ...user_profile.services.user_profile_services import UserPreferencesService
from ...subscriptions.services.referral_link_services import ReferralLinkService
from ...user_profile.models import UserPreferences
import logging

from ...utils.services import ResponseService
from ...utils.tasks import send_email_task

from lifie_backend.settings import ADMIN_NAME, EMAIL_HOST_USER
from kombu.exceptions import OperationalError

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
            CarUserPreferencesService(user).create_user_preferences(account, categories[0])
            TOKEN_SERVICE.delete_email_verification_token()

            referral_link = GetUserService().get_user_referral_link(user)

            if referral_link != '':
                referral_link_service = ReferralLinkService()
                referral_link_service.update_referral_link_count(referral_link)
                referral_link_service.activate_referral_link_subscription(referral_link, user)
            return Response({'message': '__RESPONSES__.SUCCESS.AUTHORIZATION.EMAIL_VERIFIED'})
        else:
            return Response({'errorMessage': '__RESPONSES__.ERRORS.AUTHORIZATION.INVALID_VERIFICATION_LINK'})
        
    @staticmethod
    @api_view(['POST'])
    def send_technical_pause_email(request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        if request.user.username != ADMIN_NAME:
            return ResponseService().get_success_response()
        
        data = json.loads(request.body.decode('utf-8'))

        date = data.get('date')
        hour_start = data.get('hour_start')
        hour_end = data.get('hour_end')
        
        users = User.objects.all()

        for user in users:
            try:
                user_information = UserInformation.objects.get(user=user)
                user_prefrences = UserPreferences.objects.get(user=user)
            except UserInformation.DoesNotExist:
                continue
            except UserPreferences.DoesNotExist:
                continue
            

            lang = user_prefrences.preferences['language']
            template_name = f'technical_pause_email_template_{lang}.html'

            EMAIL_BODY = render_to_string(template_name, {
                'user': user.username,
                'date': date,
                'hour_start': hour_start,
                'hour_end': hour_end 
            })

            FALLBACK_EMAIL_BODY = ''
            EMAIL_SUBJECT = ''

            if lang == 'pl':
                EMAIL_SUBJECT = 'Przerwa techniczna w Lifie'
                FALLBACK_EMAIL_BODY = f'Przerwa techniczna w Lifie w dniu {date} w godzinach {hour_start} - {hour_end}'
            elif lang == 'en':
                EMAIL_SUBJECT = 'Scheduled Maintenance on Lifie'
                FALLBACK_EMAIL_BODY = f'Scheduled maintenance on Lifie on {date} between {hour_start} - {hour_end}'


            try:
                send_email_task.delay(
                    EMAIL_SUBJECT,
                    FALLBACK_EMAIL_BODY,
                    EMAIL_HOST_USER,
                    [user_information.email],
                    html_message=EMAIL_BODY
                )
            except OperationalError:
                logger.error(f'Redis is down. Task submission failed for user {user}')

        return Response({'message': '__RESPONSES__.SUCCESS.AUTHORIZATION.TECHNICAL_PAUSE_EMAIL_SEND'})