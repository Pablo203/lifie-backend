import json

from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ...utils.services import get_user_by_id, ResponseService
from ..services.category_services import FinanceCategoryService
from ..services.account_services import FinanceAccountService
from ..services.user_preferences_services import FinanceUserPreferencesService
from ..models import FinanceAccount, FinanceCategory
import logging

logger = logging.getLogger('lifie_backend')

@method_decorator(csrf_exempt, name='dispatch')
class FinanceUserPreferencesView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        user = get_user_by_id(request.user.id)
        user_preferences = FinanceUserPreferencesService(user).get_user_preferences()
        user_preferences_values = [{
            'finance_category': user_preferences.default_finance_category.id,
            'finance_account': user_preferences.default_finance_account.id
        }]
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.USER_PREFERENCES', user_preferences_values)
    
    def put(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        try:   
            data = json.loads(request.body)

            user = get_user_by_id(request.user.id)
            try:
                category = FinanceCategoryService(user).get_category_by_id(data.get('financeCategory'))
                account = FinanceAccountService(user).get_account_by_id(data.get('financeAccount'))
                FinanceUserPreferencesService(user).update_user_finance_preferences(category, account)
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceUserPreferencesView put: {str(ex)}")
                return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY')
            except FinanceAccount.DoesNotExist as ex:
                logger.error(f"Error in FinanceUserPreferencesView put: {str(ex)}")
                return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT')

            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.USER_PREFERENCES',}, status=200)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceUserPreferencesView put: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in FinanceUserPreferencesView put: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)