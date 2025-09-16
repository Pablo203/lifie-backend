import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..serializers.serializers import FinanceReccuringIncomeSerializer

from ..models import FinanceReccuringIncome, FinanceAccount, FinanceCategory

from ...utils.services import get_user_by_id, ResponseService
from ..services.category_services import FinanceCategoryService
from ..services.account_services import FinanceAccountService
from ..services.reccuring_incomes_services import FinanceReccuringIncomeService
import logging

logger = logging.getLogger('lifie_backend')

class FinanceReccuringIncomeGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_reccuring_income_from_user_by_id(request: HttpRequest, reccuring_income_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            reccuring_income = FinanceReccuringIncomeService(user).filter_reccuring_incomes_by_id(reccuring_income_id)
        except FinanceReccuringIncome.DoesNotExist as ex:
            logger.error(f"Error in get_reccuring_income_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.RECCURING_INCOME')
        
        serializer_data = FinanceReccuringIncomeSerializer(reccuring_income, many=True).data

        serializer_data[0]['day_of_month_to_charge'] = str(serializer_data[0]['day_of_month_to_charge'])

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.RECCURING_INCOME', serializer_data)

@method_decorator(csrf_exempt, name='dispatch')
class FinanceReccuringIncomeView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        user = get_user_by_id(request.user.id)

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        reccuring_incomes = FinanceReccuringIncomeService(user).get_reccuring_incomes_for_user(order_fields)

        reccuring_incomes_list = [
            {
                'id': reccuring_income.id,
                'name': reccuring_income.name,
                'amount': reccuring_income.amount,
                'account': reccuring_income.account.name,
                'category': reccuring_income.category.name,
                'day_of_month': reccuring_income.day_of_month_to_charge,
                'is_active': reccuring_income.is_active,
                'add_everyday': reccuring_income.add_everyday
            }
            for reccuring_income in reccuring_incomes
        ]

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.RECCURING_INCOME',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    reccuring_incomes_list
                                                )

    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            account_id = data.get('account')
            category_id = data.get('category')
            amount = data.get('amount')
            name = data.get('name')
            day_of_month = data.get('day_of_month')
            add_everyday = data.get('add_everyday')

            if not user_id or not account_id or not category_id or not amount or not name or not day_of_month:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_ACC_CAT_AMOUNT_NAME_DAY_OF_MONTH'})
            
            try:
                user = get_user_by_id(user_id)
                account = FinanceAccountService(user).get_account_by_id(account_id)
                category = FinanceCategoryService(user).get_category_by_id(category_id)
            except FinanceAccount.DoesNotExist as ex:
                logger.error(f"Error in FinanceReccuringIncomeView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT'}, status=400)
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceReccuringIncomeView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=400)
            
            everyday = True if add_everyday == 'true' else False
            
            reccuring_income = FinanceReccuringIncomeService(user).create_reccuring_income_for_user(amount, name, account, category, day_of_month, everyday)

            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.RECCURING_INCOME', 'reccuring_income_id': reccuring_income.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceReccuringIncomeView post: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            reccuring_income_id = data.get('id')

            account_id = data.get('account')
            category_id = data.get('category')
            amount = data.get('amount')
            name = data.get('name')
            day_of_month = data.get('day_of_month_to_charge')
            is_active = data.get('is_active')
            add_everyday = data.get('add_everyday')

            if not account_id or not category_id or not amount or not name or not day_of_month:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.ACC_CAT_AMOUNT_NAME_DAY_OF_MONTH'})
            
            try:
                user = get_user_by_id(request.user.id)
                reccuring_income = FinanceReccuringIncomeService(user).get_reccuring_income_by_id(reccuring_income_id)
                account = FinanceAccountService(user).get_account_by_id(account_id)
                category = FinanceCategoryService(user).get_category_by_id(category_id)
            except FinanceAccount.DoesNotExist as ex:
                logger.error(f"Error in FinanceReccuringIncomeView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT'}, status=400)
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceReccuringIncomeView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=400)
            
            everyday = True if add_everyday == 'true' else False
            reccuring_income = FinanceReccuringIncomeService.update_reccuring_incomes_for_user(reccuring_income, amount, name, account, category, day_of_month, is_active, everyday)
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.RECCURING_INCOME', 'reccuring_income_id': reccuring_income.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceReccuringIncomeView put: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def delete(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            reccuring_income_id = request.GET.get('reccuring_income_id')

            if not reccuring_income_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.RECCURING_INCOME_ID'}, status=400)
        
            user = get_user_by_id(request.user.id)
            success = FinanceReccuringIncomeService(user).delete_reccuring_income_by_id(reccuring_income_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.RECCURING_INCOME'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.RECCURING_INCOME'}, status=200)
        except Exception as ex:
            logger.error(f"Error in FinanceReccuringIncomeView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)