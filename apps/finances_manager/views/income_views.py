import calendar
from datetime import datetime
import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..serializers.serializers import FinanceIncomeSerializer

from ..models import FinanceIncome, FinanceAccount, FinanceCategory

from ...utils.services import get_user_by_id, ResponseService
from ..services.category_services import FinanceCategoryService
from ..services.account_services import FinanceAccountService
from ..services.income_services import FinanceIncomeService
import logging

logger = logging.getLogger('lifie_backend')

class FinanceIncomeGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_total_incomes_from_month(request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        user = get_user_by_id(request.user.id)
        
        now = datetime.now()

        start_of_month = now.replace(day=1)
        end_of_month = now.replace(day=calendar.monthrange(now.year, now.month)[1])

        incomes = FinanceIncomeService(user).get_incomes_for_user_by_dates_ranges(start_of_month, end_of_month)

        total_incomes = {}

        for income in incomes:
            currency = income.account.currency.name[-4:-1] if income.account.currency is not None else 'empty'
            if currency in total_incomes:
                total_incomes[currency] += income.amount
            else:
                total_incomes[currency] = income.amount

        total_incomes = dict(sorted(total_incomes.items()))

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.INCOMES', total_incomes)

    @staticmethod
    @api_view(['GET'])
    def get_income_from_user_by_id(request: HttpRequest, income_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            income = FinanceIncomeService(user).get_income_by_id(income_id)
        except FinanceIncome.DoesNotExist as ex:
            logger.error(f"Error in get_income_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.INCOME')

        serializer_data = FinanceIncomeSerializer(income, many=True).data
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.INCOME', serializer_data)

    @staticmethod
    @api_view(['GET'])
    def get_incomes_by_category(request: HttpRequest, category_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        data_to_return = []
        user = get_user_by_id(request.user.id)
        try:
            category = FinanceCategoryService(user).get_category_by_id(category_id)
            incomes = FinanceIncomeService(user).get_incomes_for_user_by_category(category)

            data_to_return = [{ 'id': income.id } for income in incomes]
        except FinanceCategory.DoesNotExist as ex:
            logger.error(f"Error in get_incomes_by_category: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY')
        except FinanceIncome.DoesNotExist as ex:
            logger.error(f"Error in get_incomes_by_category: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.INCOME')

        return ResponseService().get_success_response('__RESPONSES.FETCHED.INCOMES', data_to_return)
    
    @staticmethod
    @api_view(['GET'])
    def get_incomes_for_user_from_date_range(request: HttpRequest, account_name):
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        date_from = request_data.get('date_from')
        date_to = request_data.get('date_to')

        user = get_user_by_id(request.user.id)

        try:
            if account_name == '__COMPONENTS__.EXPENSES_INCOMES.ALL_ACCOUNTS':
                excluded_accounts = FinanceAccountService(user).get_excluded_accounts()
                incomes = FinanceIncomeService(user).get_incomes_for_user_by_dates_ranges(date_from, date_to, excluded_accounts)
            else:
                account = FinanceAccountService(user).get_account_by_name(account_name)
                incomes = FinanceIncomeService(user).get_incomes_for_user_by_dates_ranges_and_account(date_from, date_to, account)
        except FinanceAccount.DoesNotExist as ex:
            logger.error(f"Error in get_incomes_for_user_from_date_range: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT')
        except FinanceIncome.DoesNotExist as ex:
            logger.error(f"Error in get_incomes_for_user_from_date_range: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.INCOME')
        
        incomes_list = [
            {
                'id': income.id,
                'category': income.category.name,
                'amount': income.amount,
                'color': income.category.color,
                'date': income.date,
                'account': income.account.name,
                'accountColor': income.account.color
            } for income in incomes
        ]

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.INCOMES', incomes_list)

    @staticmethod
    @api_view(['GET'])
    def get_incomes_by_account(request: HttpRequest, account_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        data_to_return = []
        user = get_user_by_id(request.user.id)
        try:
            account = FinanceAccountService(user).get_account_by_id(account_id)
            incomes = FinanceIncomeService(user).get_incomes_for_user_by_account(account)

            data_to_return = [{ 'id': income.id } for income in incomes]
        except FinanceAccount.DoesNotExist as ex:
            logger.error(f"Error in get_incomes_by_account: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT')
        except FinanceIncome.DoesNotExist as ex:
            logger.error(f"Error in get_incomes_by_account: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.INCOME')

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.INCOMES', data_to_return)

class FinanceIncomePut:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['PUT'])
    def change_incomes_category_on_delete(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            user = get_user_by_id(request.user.id)
            old_category = FinanceCategoryService(user).get_category_by_id(data.get('old_category_id'))
            new_category = FinanceCategoryService(user).get_category_by_id(data.get('new_category_id'))

            FinanceIncomeService(user).update_incomes_category_by_category(old_category, new_category)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in change_incomes_category_on_delete: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in change_incomes_category_on_delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
        return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.INCOMES_CATEGORY'}, status=200)

    @staticmethod
    @api_view(['PUT'])
    def change_incomes_category(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            user = get_user_by_id(request.user.id)
            category = FinanceCategoryService(user).get_category_by_id(data.get('category_id'))
            ids_list = data.get('ids_list')

            FinanceIncomeService(user).update_incomes_category_by_ids(category, ids_list)
        except json.JSONDecodeError as ex:
            logger.error(f"Error in change_incomes_category: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in change_incomes_category: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
        return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.INCOMES_CATEGORY'}, status=200)

    @staticmethod
    @api_view(['PUT'])
    def change_incomes_account_on_delete(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            user = get_user_by_id(request.user.id)
            old_account = FinanceAccountService(user).get_account_by_id(data.get('old_account_id'))
            new_account = FinanceAccountService(user).get_account_by_id(data.get('new_account_id'))

            FinanceIncomeService(user).update_incomes_account_by_account(old_account, new_account)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in change_incomes_account_on_delete: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in change_incomes_account_on_delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
        return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.INCOMES_ACCOUNT'}, status=200)

    @staticmethod
    @api_view(['PUT'])
    def change_incomes_account(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)
            
            user = get_user_by_id(request.user.id)
            account = FinanceAccountService(user).get_account_by_id(data.get('account_id'))
            ids_list = data.get('ids_list')

            FinanceIncomeService(user).update_incomes_account_by_ids(account, ids_list)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in change_incomes_account: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in change_incomes_account: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
        return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.INCOMES_ACCOUNT'}, status=200)

@method_decorator(csrf_exempt, name='dispatch')
class FinanceIncomeView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        date_from = request_data.get('date_from')
        date_to = request_data.get('date_to')
        account_name = request_data.get('account_name')

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        user = get_user_by_id(request.user.id)

        try:
            if account_name == '__COMPONENTS__.EXPENSES_INCOMES.ALL_ACCOUNTS':
                incomes = FinanceIncomeService(user).get_incomes_for_user_by_dates_ranges(date_from, date_to, order_fields=order_fields)
            else:
                account = FinanceAccountService(user).get_account_by_name(account_name)
                incomes = FinanceIncomeService(user).get_incomes_for_user_by_dates_ranges_and_account(date_from, date_to, account, order_fields)
        except FinanceAccount.DoesNotExist as ex:
            logger.error(f"Error in FinanceIncomeView get: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT')
        except FinanceIncome.DoesNotExist as ex:
            logger.error(f"Error in FinanceIncomeView get: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.INCOME')

        incomes_list = [
            {
                'id': income.id,
                'description': income.description,
                'category': income.category.name,
                'categoryColor': income.category.color,
                'amount': f'{income.amount} {income.account.currency.symbol}' if income.account.currency is not None else f'{income.amount} ',
                'date': income.date,
            } 
            for income in incomes
        ]

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.INCOMES',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    incomes_list
                                                )

    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            description = data.get('description')
            category_id = data.get('category')
            amount = data.get('amount')
            date = data.get('date')
            account_id = data.get('account')
            
            if not user_id or not category_id or not amount or not date or not description:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_CAT_AMOUNT_DESC_ACC_DATE'}, status=400)

            try:
                user = get_user_by_id(user_id)
                category = FinanceCategoryService(user).get_category_by_id(category_id)
                account = FinanceAccountService(user).get_account_by_id(account_id)
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceIncomeView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=404)
            except FinanceAccount.DoesNotExist as ex:
                logger.error(f"Error in FinanceIncomeView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT'}, status=404)

            income = FinanceIncomeService(user).create_income_for_user(description, category, amount, date, account)
            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.INCOME', 'income_id': income.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceIncomeView post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)

    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            income_id = data.get('id')

            description = data.get('description')
            amount = data.get('amount')
            date = data.get('date')
            category_id = data.get('category')
            account_id = data.get('account')

            if not amount or not date or not category_id or not account_id or not description:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.AMOUNT_DATE_CAT_ID_DESC_ACC_ID'}, status=404)

            try:
                income = FinanceIncome.objects.get(id=income_id)
                category = FinanceCategory.objects.get(id=category_id)
                account = FinanceAccount.objects.get(id=account_id)
            except FinanceIncome.DoesNotExist as ex:
                logger.error(f"Error in FinanceIncomeView put: {str(ex)}")
                return Response ({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.INCOME'})
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceIncomeView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=404)
            except FinanceAccount.DoesNotExist as ex:
                logger.error(f"Error in FinanceIncomeView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT'}, status=404)
            
            income = FinanceIncomeService.update_income_for_user(income, description, amount, date, category, account)
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.INCOME', 'income_id': income.id})

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceIncomeView put: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in FinanceIncomeView put: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)


    def delete(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            income_id = request.GET.get('income_id')

            if not income_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.INCOME_ID'}, status=400)
            user = get_user_by_id(request.user.id)
            success = FinanceIncomeService(user).delete_income_by_id(income_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.INCOME'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.INCOME'}, status=200)

        except Exception as ex:
            logger.error(f"Error in FinanceIncomeView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)