from rest_framework.decorators import api_view
from rest_framework.response import Response

from django.http import HttpRequest

from ..services.admin_statistics_services import AdminStatisticService

from ...utils.services import get_user_by_id, ResponseService
from lifie_backend.settings import ADMIN_NAME

import logging

logger = logging.getLogger('lifie_backend')

class AdminStatisticGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def check_if_user_is_admin(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        user = get_user_by_id(request.user.id)

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.IS_ADMIN', user.username == ADMIN_NAME)
    
    @staticmethod
    @api_view(['GET'])
    def get_admin_dashboard_data(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        user = get_user_by_id(request.user.id)

        if user.username != ADMIN_NAME:
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.AUTHORIZATION.NOT_ADMIN')
        
        admin_statistic_service = AdminStatisticService()
        
        data_to_return = {}

        # Users data
        data_to_return['total_active_users'] = admin_statistic_service.get_total_active_users()
        data_to_return['total_not_activated_users'] = admin_statistic_service.get_total_not_activated_users()
        data_to_return['logged_in_last_30_days_users'] = admin_statistic_service.get_logged_in_last_month_users()

        # Subscriptions data
        data_to_return['last_month_finance_trial_subscriptions'] = admin_statistic_service.get_last_month_trial_subscription_by_type('finances')
        data_to_return['last_month_finance_subscriptions'] = admin_statistic_service.get_last_month_subscription_by_type('finances')

        data_to_return['current_trial_finance_subscriptions'] = admin_statistic_service.get_current_trial_subscription_by_type('finances')
        data_to_return['current_finance_subscriptions'] = admin_statistic_service.get_current_subscription_by_type('finances')
        
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.STATISTICS', data_to_return)