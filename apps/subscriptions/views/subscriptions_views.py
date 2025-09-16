from datetime import datetime
from dateutil.relativedelta import relativedelta
import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import UserSubscriptions

from ...utils.services import get_user_by_id, ResponseService
from ..services.subscriptions_services import UserSubscriptionsService, SubscriptionService, \
    SubscriptionDurationService
from ...user_profile.services.notification_services import UserNotificationService

from ..serializers.user_subscription_serializers import UserSubscriptionSerializer
from ..serializers.subscriptions_serializers import SubscriptionTypeSerializer, SubscriptionDurationSerializer
import logging

logger = logging.getLogger('lifie_backend')

class SubscriptionsGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_subscriptions_types(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        subscriptions_types = SubscriptionService().get_subscriptions_types()
        serializer_data = SubscriptionTypeSerializer(subscriptions_types, many=True).data

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.SUBSCRIPTIONS_TYPES', serializer_data)
    
class SubscriptionDurationsGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_subscription_durations(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        subscription_durations = SubscriptionDurationService().get_subscription_durations()
        serializer_data = SubscriptionDurationSerializer(subscription_durations, many=True).data

        for data in serializer_data:
            data['name'] = data['duration']

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.SUBSCRIPTION_DURATIONS', serializer_data)

@method_decorator(csrf_exempt, name='dispatch')
class UserSubscriptionsView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            user_subscriptions = UserSubscriptionsService(user).get_user_subscriptions_for_table()
            
        except UserSubscriptions.DoesNotExist as ex:
            logger.error(f"Error in UserSubscriptionsView get: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERROR.NOT_FOUND.DATA')

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.USER_PREFERENCES', user_subscriptions)

    
    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode('utf-8'))

            user_id = request.user.id
            subscription_type_name = data.get('subscription_type')
        
            if not user_id or not subscription_type_name:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_SUBSCRIPTION'})

            user = get_user_by_id(user_id)

            subscription_type_id = SubscriptionService().get_subscription_type_by_name(subscription_type_name)
            user_subscription = UserSubscriptionsService(user).get_trial_user_subscription_by_type(subscription_type_id)

            if user_subscription:
                return ResponseService().get_error_response('__RESPONSES__.ERRORS.TRIAL_USED')


            subscription = SubscriptionService().get_subscription_by_type(subscription_type_name)
            subscription_status = SubscriptionService().get_subscription_status_by_name('trial')

            UserSubscriptionsService(user).create_trial_user_subscription(
                subscription,
                datetime.now() + relativedelta(weeks=1),
                datetime.now(),
                subscription_status
            )

            UserNotificationService(user).create_notification('trial_subscription_started')

            return ResponseService().get_success_response('__RESPONSES__.SUCCESS.CREATED.TRIAL_SUBSCRIPTION', '')

        except json.JSONDecodeError as ex:
            logger.error(f"Error in UserSubscriptionsView post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
    
@api_view(['GET'])
def get_non_expired_user_subscription_by_type(request, subscription_type: str) -> Response:
    logger.info(f"User {request.user} accessed {request.path}")
    user = get_user_by_id(request.user.id)
    subscription_type_id = SubscriptionService().get_subscription_type_by_name(subscription_type)
    user_subscription = UserSubscriptionsService(user).get_non_expired_user_subscription_by_type(subscription_type_id)

    serializer_data = UserSubscriptionSerializer(user_subscription, many=True).data
    return ResponseService().get_success_response('__RESPONSES__.FETCHED.USER_SUBSCRIPTIONS', serializer_data)

@api_view(['GET'])
def get_trial_user_subscription_by_type(request, subscription_type: str) -> Response:
    logger.info(f"User {request.user} accessed {request.path}")
    user = get_user_by_id(request.user.id)
    subscription_type_id = SubscriptionService().get_subscription_type_by_name(subscription_type)
    user_subscription = UserSubscriptionsService(user).get_trial_user_subscription_by_type(subscription_type_id)

    serializer_data = UserSubscriptionSerializer(user_subscription, many=True).data
    return ResponseService().get_success_response('__RESPONSES__.FETCHED.USER_TRIAL_SUBSCRIPTION', serializer_data)

@api_view(['GET'])
def get_user_subscriptions(request: HttpRequest) -> Response:
    logger.info(f"User {request.user} accessed {request.path}")
    try:
        user = get_user_by_id(request.user.id)
        user_subscriptions = UserSubscriptionsService(user).get_user_subscriptions()
    except UserSubscriptions.DoesNotExist as ex:
        logger.error(f"Error in get_user_subscriptions: {str(ex)}")
        return ResponseService().get_error_response('__RESPONSES__.ERROR.NOT_FOUND.DATA')

    return ResponseService().get_success_response('__RESPONSES__.FETCHED.USER_PREFERENCES', user_subscriptions)

@api_view(['POST'])
def cancel_all_user_subscriptions(request: HttpRequest) -> Response:
    logger.info(f"User {request.user} accessed {request.path}")
    try:
        user = get_user_by_id(request.user.id)
        UserSubscriptionsService(user).cancel_all_user_subscriptions()
    except UserSubscriptions.DoesNotExist as ex:
        logger.error(f"Error in cancel_all_user_subscriptions: {str(ex)}")
        return ResponseService().get_success_response('__RESPONSES__.SUCCESS.DELETED')
    
    return ResponseService().get_success_response('__RESPONSES__.SUCCESS.DELETED')