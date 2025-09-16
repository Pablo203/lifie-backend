import json
from datetime import datetime

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import SubscriptionType, SubscriptionDuration, PremiumCode

from ...utils.services import get_user_by_id, ResponseService

from ..services.subscriptions_services import UserSubscriptionsService, SubscriptionService, \
    SubscriptionDurationService
from ..services.premium_code_services import PremiumCodeService
from ..serializers.premium_code_serializers import PremiumCodeSerializer

import logging
from lifie_backend.settings import ADMIN_NAME

logger = logging.getLogger('lifie_backend')

class PremiumCodePost:
    @staticmethod
    @api_view(['POST'])
    def use_premium_code(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        
        try:
            user = get_user_by_id(request.user.id)
            data = json.loads(request.body.decode("utf-8"))

            premium_code = PremiumCodeService().get_premium_code_by_code(data.get('code'))

            if not premium_code.enabled:
                return ResponseService().get_success_response('', False)

            if premium_code.expiry_date < datetime.now().date():
                return ResponseService().get_success_response('', False)
            
            if PremiumCodeService().check_if_user_used_code(premium_code, user):
                return ResponseService().get_success_response('__RESPONSES__.ERRORS.SUBSCRIPTIONS.PREMIUM_CODE_ALREADY_USED', False)
            
            subscriptions = UserSubscriptionsService(user).get_non_expired_user_subscription_by_type(premium_code.subscription_type)

            if (subscriptions.count() > 0):
                return ResponseService().get_success_response('__RESPONSES__.ERRORS.SUBSCRIPTIONS.ACTIVE_SUBSCRIPTION', False)

            PremiumCodeService().activate_premium_code(premium_code, user)
            
            return ResponseService().get_success_response('', True)
        except PremiumCode.DoesNotExist as ex:
            logger.warning(f"Warning in get_premium_code_by_id: {str(ex)}")
            return ResponseService().get_success_response('', False)
        except json.JSONDecodeError as ex:
            logger.error(f"Error in PremiumCodeViews post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)

@method_decorator(csrf_exempt, name='dispatch')
class PremiumCodeUtil(APIView):
    def get(self, request: HttpRequest, premium_code_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            if user.username != ADMIN_NAME:
                return ResponseService().get_error_response('')
            premium_code = PremiumCodeService().filter_premium_code_by_id(premium_code_id)
        except PremiumCode.DoesNotExist as ex:
            logger.error(f"Error in filter_premium_code_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.PREMIUM_CODE')

        serializer_data = PremiumCodeSerializer(premium_code, many=True).data
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.PREMIUM_CODE', serializer_data)
    
    def put(self, request, premium_code_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        PremiumCodeService().enable_disable_premium_code_status(premium_code_id)
        return ResponseService().get_success_response('__RESPONSES__.UPDATED.PREMIUM_CODE')

@method_decorator(csrf_exempt, name='dispatch')
class PremiumCodeViews(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")

        user = get_user_by_id(request.user.id)
        if user.username != ADMIN_NAME:
            return ResponseService().get_error_response('')

        request_data = request.GET

        premium_codes = PremiumCodeService().get_premium_codes()

        referral_links_list = [
            {
                'id': code.id,
                'code': code.code,
                'registered_users': code.registered_users,
                'enabled': code.enabled,
                'expiry_date': code.expiry_date,
                'subscription_type': code.subscription_type.name,
                'duration': code.duration.duration
            } for code in premium_codes
        ]

        return ResponseService().get_pagination_response(
                                                    False,
                                                    '__RESPONSES__.FETCHED.PREMIUM_CODES',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    referral_links_list
                                                )
    
    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")

        try:
            user = get_user_by_id(request.user.id)
            if user.username != ADMIN_NAME:
                return ResponseService().get_error_response('')
        
            data = json.loads(request.body.decode("utf-8"))

            code = data.get('code')
            expiry_date = data.get('expiry_date')
            subscription_type = data.get('subscription_type')
            duration = data.get('duration')

            if not code or not expiry_date or not subscription_type or not duration:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CODE_EXPIRY_DATE'}, status=400)
            
            try:
                subscription_type = SubscriptionService().get_subscription_type_by_id(subscription_type)
                duration = SubscriptionDurationService().get_subscription_duration_by_id(duration)
            except SubscriptionType.DoesNotExist as ex:
                logger.error(f"Error in PremiumCodeViews post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.SUBSCRIPTION_TYPE'}, status=404)
            except SubscriptionDuration.DoesNotExist as ex:
                logger.error(f"Error in PremiumCodeViews post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.SUBSCRIPTION_DURATION'}, status=404)
            
            premium_code = PremiumCodeService().create_premium_code(code, expiry_date, subscription_type, duration)
            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.PREMIUM_CODE', 'premium_code_id': premium_code.id}, status=201)
        except json.JSONDecodeError as ex:
            logger.error(f"Error in PremiumCodeViews post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request: HttpRequest) -> Response:
        try:
            logger.info(f"User {request.user} accessed {request.path}")

            user = get_user_by_id(request.user.id)
            if user.username != ADMIN_NAME:
                return ResponseService().get_error_response('')
            
            data = json.loads(request.body)

            premium_code_id = data.get('id')
            code = data.get('code')
            expiry_date = data.get('expiry_date')
            subscription_type = data.get('subscription_type')
            duration = data.get('duration')

            if not premium_code_id or not code or not expiry_date:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.PREMIUM_CODE_ID_CODE_EXPIRY_DATE'}, status=400)
            
            try:
                premium_code = PremiumCodeService().get_premium_code_by_id(premium_code_id)
                subscription_type = SubscriptionService().get_subscription_type_by_id(subscription_type)
                duration = SubscriptionDurationService().get_subscription_duration_by_id(duration)
            except PremiumCode.DoesNotExist as ex:
                logger.error(f"Error in PremiumCodeViews put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.PREMIUM_CODE'}, status=404)
            except SubscriptionType.DoesNotExist as ex:
                logger.error(f"Error in PremiumCodeViews put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.SUBSCRIPTION_TYPE'}, status=404)
            except SubscriptionDuration.DoesNotExist as ex:
                logger.error(f"Error in PremiumCodeViews put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.SUBSCRIPTION_DURATION'}, status=404)
            
            premium_code = PremiumCodeService().update_premium_code(premium_code, code, expiry_date, subscription_type, duration)

            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.PREMIUM_CODE', 'premium_code_id': premium_code.id}, status=200)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in PremiumCodeViews put: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in PremiumCodeViews put: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)

    def delete(self, request: HttpRequest) -> Response:
        try:
            logger.info(f"User {request.user} accessed {request.path}")
            premium_code_id = request.GET.get('premium_code_id')

            user = get_user_by_id(request.user.id)
            if user.username != ADMIN_NAME:
                return ResponseService().get_error_response('')

            if not premium_code_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.PREMIUM_CODE_ID'}, status=400)

            success = PremiumCodeService().delete_premium_code(premium_code_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.PREMIUM_CODE'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.PREMIUM_CODE'}, status=200)

        except Exception as ex:
            logger.error(f"Error in PremiumCodeViews delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        