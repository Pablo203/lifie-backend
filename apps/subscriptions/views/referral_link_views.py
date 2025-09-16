import json
from datetime import datetime

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import ReferralLink, SubscriptionType, SubscriptionDuration

from ...utils.services import get_user_by_id, ResponseService
from ..services.referral_link_services import ReferralLinkService
from ..serializers.referral_link_serializers import ReferralLinkSerializer
from ..services.subscriptions_services import SubscriptionService, SubscriptionDurationService

import logging
from lifie_backend.settings import ADMIN_NAME

logger = logging.getLogger('lifie_backend')

class ReferralLinkPost:
    @staticmethod
    @api_view(['POST'])
    @permission_classes([AllowAny])
    def check_referall_link(request, referral_link_name: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            referral_link = ReferralLinkService().get_referral_link_by_name(referral_link_name)
            is_valid = True
            if not referral_link.enabled:
                is_valid = False
            if referral_link.expiry_date < datetime.now().date():
                is_valid = False
            return ResponseService().get_success_response('', is_valid)
        except ReferralLink.DoesNotExist as ex:
            logger.warning(f"Error in get_referral_link_by_id: {str(ex)}")
            return ResponseService().get_success_response('', False)

@method_decorator(csrf_exempt, name='dispatch')
class ReferralLinkUtil(APIView):
    def get(self, request, referral_link_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            if user.username != ADMIN_NAME:
                return ResponseService().get_error_response('')
            referral_link = ReferralLinkService().filter_referral_link_by_id(referral_link_id)
        except ReferralLink.DoesNotExist as ex:
            logger.error(f"Error in filter_referral_link_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.REFERRAL_LINK')

        serializer_data = ReferralLinkSerializer(referral_link, many=True).data
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.REFERRAL_LINK', serializer_data)
    
    def put(self, request, referral_link_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        ReferralLinkService().enable_disable_referral_link_status(referral_link_id)
        return ResponseService().get_success_response('__RESPONSES__.UPDATED.REFERRAL_LINK')
    

@method_decorator(csrf_exempt, name='dispatch')
class ReferralLinkViews(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")

        user = get_user_by_id(request.user.id)
        if user.username != ADMIN_NAME:
            return ResponseService().get_error_response('')

        request_data = request.GET

        referral_links = ReferralLinkService().get_referral_links()

        referral_links_list = [
            {
                'id': link.id,
                'name': link.name,
                'registered_users': link.registered_users,
                'enabled': link.enabled,
                'expiry_date': link.expiry_date,
                'subscription_type': link.subscription_type.name,
                'duration': link.duration.duration
            } for link in referral_links
        ]

        return ResponseService().get_pagination_response(
                                                    False,
                                                    '__RESPONSES__.FETCHED.REFFERAL_LINKS',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    referral_links_list
                                                )

    def post(self, request: HttpRequest) -> Response:
        try:
            logger.info(f"User {request.user} accessed {request.path}")

            user = get_user_by_id(request.user.id)
            if user.username != ADMIN_NAME:
                return ResponseService().get_error_response('')
        
            data = json.loads(request.body.decode("utf-8"))

            name = data.get('name')
            expiry_date = data.get('expiry_date')
            subscription_type = data.get('subscription_type')
            duration = data.get('duration')

            if not name or not expiry_date or not subscription_type or not duration:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.NAME_EXPIRY_DATE'}, status=400)
            
            try:
                subscription_type = SubscriptionService().get_subscription_type_by_id(subscription_type)
                duration = SubscriptionDurationService().get_subscription_duration_by_id(duration)
            except SubscriptionType.DoesNotExist as ex:
                logger.error(f"Error in PremiumCodeViews post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.SUBSCRIPTION_TYPE'}, status=404)
            except SubscriptionDuration.DoesNotExist as ex:
                logger.error(f"Error in PremiumCodeViews post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.SUBSCRIPTION_DURATION'}, status=404)
            
            refferal_link = ReferralLinkService().create_referral_link(name, expiry_date, subscription_type, duration)
            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.REFERRAL_LINK', 'refferal_link_id': refferal_link.id}, status=201)
        except json.JSONDecodeError as ex:
            logger.error(f"Error in ReferralLinksViews post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request: HttpRequest) -> Response:
        try:
            logger.info(f"User {request.user} accessed {request.path}")

            user = get_user_by_id(request.user.id)
            if user.username != ADMIN_NAME:
                return ResponseService().get_error_response('')
            
            data = json.loads(request.body)

            referral_link_id = data.get('id')
            name = data.get('name')
            expiry_date = data.get('expiry_date')
            subscription_type = data.get('subscription_type')
            duration = data.get('duration')

            if not referral_link_id or not name or not expiry_date:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.REFERRAL_LINK_ID_NAME_EXPIRY_DATE'}, status=400)
            
            try:
                referral_link = ReferralLinkService().get_referral_link_by_id(referral_link_id)
                subscription_type = SubscriptionService().get_subscription_type_by_id(subscription_type)
                duration = SubscriptionDurationService().get_subscription_duration_by_id(duration)
            except ReferralLink.DoesNotExist as ex:
                logger.error(f"Error in ReferralLinksViews put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.REFERRAL_LINK'}, status=404)
            except SubscriptionType.DoesNotExist as ex:
                logger.error(f"Error in PremiumCodeViews put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.SUBSCRIPTION_TYPE'}, status=404)
            except SubscriptionDuration.DoesNotExist as ex:
                logger.error(f"Error in PremiumCodeViews put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.SUBSCRIPTION_DURATION'}, status=404)
            
            referral_link = ReferralLinkService().update_referral_link(referral_link, name, expiry_date, subscription_type, duration)

            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.REFERRAL_LINK', 'referral_link_id': referral_link.id}, status=200)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in ReferralLinksViews put: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in ReferralLinksViews put: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)

    def delete(self, request: HttpRequest) -> Response:
        try:
            logger.info(f"User {request.user} accessed {request.path}")
            referral_link_id = request.GET.get('referral_link_id')

            user = get_user_by_id(request.user.id)
            if user.username != ADMIN_NAME:
                return ResponseService().get_error_response('')

            if not referral_link_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.REFERRAL_LINK_ID'}, status=400)

            success = ReferralLinkService().delete_referral_link(referral_link_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.REFERRAL_LINK'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.REFERRAL_LINK'}, status=200)

        except Exception as ex:
            logger.error(f"Error in ReferralLinksViews delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)