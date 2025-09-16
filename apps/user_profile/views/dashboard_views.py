from rest_framework.decorators import api_view
from rest_framework.response import Response

from django.http import HttpRequest

from ...utils.services import get_user_by_id, ResponseService
from ..services.dashboard_services import DashboardService
import logging

logger = logging.getLogger('lifie_backend')

@api_view(['GET'])
def get_dashboard_finance_chart_info(request: HttpRequest) -> Response:
    logger.info(f"User {request.user} accessed {request.path}")
    user = get_user_by_id(request.user.id)

    lang = request.GET.get('lang')

    return ResponseService().get_success_response(
            '__RESPONSES__.FETCHED.DATA',
            DashboardService(user).get_dashboard_chart_data(lang)
        )