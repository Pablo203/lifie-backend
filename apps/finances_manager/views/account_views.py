from datetime import date
import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import FinanceAccount, FinanceCurrency

from ..serializers.serializers import FinanceAccountSerializer
from ..serializers.serializers_dropdowns import FinanceAccountDropdownSerializer

from ...utils.services import get_user_by_id, ResponseService

from ..services.account_services import FinanceAccountService
from ..services.currency_services import FinanceCurrencyService
from ..services.expense_service import FinanceExpenseService
from ..services.income_services import FinanceIncomeService

from ...user_profile.services.user_profile_services import UserPreferencesService

from ..translations import account_details_translations

import logging

logger = logging.getLogger('lifie_backend')

class FinanceAccountGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_user_accounts(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        user_id = request.user.id
        user = get_user_by_id(user_id)
        accounts = FinanceAccountService(user).get_accounts_for_user(['name'])

        serializer_data = FinanceAccountDropdownSerializer(accounts, many=True).data
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.ACCOUNTS', serializer_data)

    @staticmethod
    @api_view(['GET'])
    def get_user_account_by_name(request: HttpRequest, account_name: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        data_to_return = []
        try:
            user = get_user_by_id(request.user.id)
            account = FinanceAccountService(user).get_account_by_name(account_name)
            data_to_return = [{'id': account.id, 'name': account.name}]
        except FinanceAccount.DoesNotExist as ex:
            logger.error(f"Error in get_user_account_by_name: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT', data_to_return)

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.ACCOUNT', data_to_return)

    @staticmethod
    @api_view(['GET'])
    def get_account_from_user_by_id(request: HttpRequest, account_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            account = FinanceAccountService(user).filter_account_by_id(account_id)

        except FinanceAccount.DoesNotExist as ex:
            logger.error(f"Error in get_account_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT')

        serializer_data = FinanceAccountSerializer(account, many=True).data
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.ACCOUNT', serializer_data)
    
    @staticmethod
    @api_view(['GET'])
    def get_accounts_states(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        user = get_user_by_id(request.user.id)
        state = FinanceAccountService(user).get_accounts_state()

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.ACCOUNT', state)
    
    @staticmethod
    @api_view(['GET'])
    def get_user_account_details(request: HttpRequest, account_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user_id = request.user.id
            user = get_user_by_id(user_id)
            finance_account_service = FinanceAccountService(user)
            account = finance_account_service.get_account_by_id(account_id)
        except FinanceAccount.DoesNotExist as ex:
            logger.error(f"Error in get_user_account_details: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT')
        
        user_prefrences = UserPreferencesService(user).get_user_preferences()
        lang = user_prefrences.preferences['language']
        first_day = date.today().replace(day=1)
        last_day = date.today()

        account_details_translation = account_details_translations.get(lang, account_details_translations['pl'])

        finance_income_service = FinanceIncomeService(user)
        finance_expense_service = FinanceExpenseService(user)
        data_to_return = {}

        data_to_return['currency'] = account.currency.symbol if account.currency is not None else ''
        data_to_return['state'] = finance_account_service.get_account_state(account)
        data_to_return['expenses'] = finance_expense_service.get_total_expenses_for_user_by_dates_and_account(first_day, last_day, account)
        data_to_return['incomes'] = finance_income_service.get_total_incomes_for_user_by_dates_and_account(first_day, last_day, account)


        data_to_return['percentage_expense'] = finance_expense_service.get_percentage_expense_for_account_from_total_in_dates_ranges(first_day, last_day, account)
        data_to_return['percentage_income'] = finance_income_service.get_percentage_income_for_account_from_total_in_dates_ranges(first_day, last_day, account)

        data_to_return['remaining_accounts_name'] = account_details_translation['remaining_accounts']

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.ACCOUNTS', data_to_return)

class FinanceAccountPut:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['PUT'])
    def update_account_exclude_from_total_balance(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user = get_user_by_id(request.user.id)
            accounts_ids = data.get('accountsIds')

            FinanceAccountService(user).change_exclude_from_total_balance_value(accounts_ids)
        
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.ACCOUNT'}, status=200)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in update_account_exclude_from_total_balance: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)

@method_decorator(csrf_exempt, name='dispatch')
class FinanceAccountView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        user = get_user_by_id(request.user.id)

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        account_service = FinanceAccountService(user)
        
        accounts = account_service.get_accounts_for_user(order_fields)
        accounts_list = [
            {
                'id': account.id,
                'name': account.name,
                'exclude_from_total_balance': account.exclude_from_total_balance,
                'color': account.color,
                'state':  account_service.get_account_state(account),
                'currency': f'{account.currency.name} - {account.currency.symbol}' if account.currency is not None else '',
                'currencySymbol': account.currency.symbol if account.currency is not None else ''
            } for account in accounts
        ]

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.ACCOUNTS',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    accounts_list
                                                )

    def post(self, request: HttpRequest) -> Response:
        try:
            logger.info(f"User {request.user} accessed {request.path}")
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            name = data.get('name')
            color = data.get('color')
            exclude_from_total_balance = data.get('exclude_from_total_balance')
            currency_id = data.get('currency')
            currency = None

            if (exclude_from_total_balance == 'true'):
                exclude_from_total_balance = True
            elif (exclude_from_total_balance == 'false'):
                exclude_from_total_balance = False

            if not user_id or not name or not color or not currency_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_NAME_CURRENCY_ID'}, status=400)

            user = get_user_by_id(user_id)

            try:
                currency = FinanceCurrencyService().get_currency_by_id(currency_id)
            except FinanceCurrency.DoesNotExist as ex:
                logger.error(f"Error in FinanceAccountView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CURRENCY'}, status=404)

            account = FinanceAccountService(user).create_account_for_user(
                name,
                exclude_from_total_balance,
                color,
                currency
            )
            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.ACCOUNT', 'account_id': account.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceAccountView post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        

    def put(self, request: HttpRequest) -> Response:
        try:
            logger.info(f"User {request.user} accessed {request.path}")
            data = json.loads(request.body)

            account_id = data.get('id')
            name = data.get('name')
            color = data.get('color')
            exclude_from_total_balance = data.get('exclude_from_total_balance')
            currency_id = data.get('currency')
            currency = None

            if (exclude_from_total_balance == 'true'):
                exclude_from_total_balance = True
            elif (exclude_from_total_balance == 'false'):
                exclude_from_total_balance = False

            if not account_id or not name or not color or not currency_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.ACC_ID_NAME_CURRENCY_ID'}, status=400)

            try:
                user = get_user_by_id(request.user.id)
                account = FinanceAccountService(user).get_account_by_id(account_id)
                currency = FinanceCurrencyService().get_currency_by_id(currency_id)
            except FinanceAccount.DoesNotExist as ex:
                logger.error(f"Error in FinanceAccountView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT'}, status=404)
            except FinanceCurrency.DoesNotExist as ex:
                logger.error(f"Error in FinanceAccountView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CURRENCY'}, status=404)

            account = FinanceAccountService.update_account_for_user(
                account,
                name,
                exclude_from_total_balance,
                color,
                currency
            )
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.ACCOUNT', 'account_id': account.id}, status=200)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceAccountView put: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in FinanceAccountView put: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)

    def delete(self, request: HttpRequest) -> Response:
        try:
            logger.info(f"User {request.user} accessed {request.path}")
            account_id = request.GET.get('account_id')

            if not account_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.ACCOUNT_ID'}, status=400)
            user = get_user_by_id(request.user.id)
            success = FinanceAccountService(user).delete_account_by_id(account_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.ACCOUNT'}, status=200)

        except Exception as ex:
            logger.error(f"Error in FinanceAccountView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
