import calendar
from datetime import datetime
import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..serializers.serializers import FinanceExpenseSerializer

from ..models import FinanceExpense, FinanceAccount, FinanceCategory

from ...utils.services import get_user_by_id, ResponseService
from ..services.budget_services import FinanceBudgetService
from ..services.category_services import FinanceCategoryService
from ..services.account_services import FinanceAccountService
from ..services.expense_service import FinanceExpenseService

from ...user_profile.services.notification_services import UserNotificationService
import logging

logger = logging.getLogger('lifie_backend')

class FinanceExpenseGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_expense_from_user_by_id(request: HttpRequest, expense_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            expense = FinanceExpenseService(user).get_expense_list_by_id(expense_id)
        except FinanceExpense.DoesNotExist as ex:
            logger.error(f"Error in get_expense_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.EXPENSE')

        serializer_data = FinanceExpenseSerializer(expense, many=True).data
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.EXPENSE', serializer_data)

    @staticmethod
    @api_view(['GET'])
    def get_expenses_by_category(request: HttpRequest, category_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        data_to_return = []
        try:
            user = get_user_by_id(request.user.id)
            category = FinanceCategoryService(user).get_category_by_id(category_id)
            expenses = FinanceExpenseService(user).get_expenses_for_user_by_category(category)

            data_to_return = [{ 'id': expense.id } for expense in expenses]
        except FinanceExpense.DoesNotExist as ex:
            logger.error(f"Error in get_expenses_by_category: {str(ex)}")
            return ResponseService().get_error_response('__REPONSES__.ERRORS.NOT_FOUND.EXPENSE', data_to_return)

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.EXPENSES', data_to_return)
    
    @staticmethod
    @api_view(['GET'])
    def get_expenses_by_account(request: HttpRequest, account_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        data_to_return = []
        try:
            user = get_user_by_id(request.user.id)
            account = FinanceAccountService(user).get_account_by_id(account_id)
            expenses = FinanceExpenseService(user).get_expenses_for_user_by_account(account)

            data_to_return = [{ 'id': expense.id } for expense in expenses]
        except FinanceExpense.DoesNotExist as ex:
            logger.error(f"Error in get_expenses_by_account: {str(ex)}")
            return ResponseService().get_error_response('__REPONSES__.ERRORS.NOT_FOUND.EXPENSE', data_to_return)

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.EXPENSES', data_to_return)

    @staticmethod
    @api_view(['GET'])
    def get_expenses_for_user_from_date_range(request: HttpRequest, account_name):
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        date_from = request_data.get('date_from')
        date_to = request_data.get('date_to')

        user = get_user_by_id(request.user.id)

        if account_name == '__COMPONENTS__.EXPENSES_INCOMES.ALL_ACCOUNTS':
            excluded_accounts = FinanceAccountService(user).get_excluded_accounts()
            expenses = FinanceExpenseService(user).get_expenses_for_user_by_dates_ranges(date_from, date_to, excluded_accounts)
        else:
            account = FinanceAccountService(user).get_account_by_name(account_name)
            expenses = FinanceExpenseService(user).get_expenses_for_user_by_dates_ranges_and_account(date_from, date_to, account)

        expenses_list = [
            {
                'id': expense.id,
                'category': expense.category.name,
                'amount': expense.amount,
                'color': expense.category.color,
                'date': expense.date,
                'account': expense.account.name,
                'accountColor': expense.account.color
            } for expense in expenses
        ]

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.EXPENSES', expenses_list)

    @staticmethod
    @api_view(['GET'])
    def get_total_expenses_from_month(request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        user = get_user_by_id(request.user.id)
        
        now = datetime.now()

        start_of_month = now.replace(day=1)
        end_of_month = now.replace(day=calendar.monthrange(now.year, now.month)[1])

        expenses = FinanceExpenseService(user).get_expenses_for_user_by_dates_ranges(start_of_month, end_of_month)

        total_expenses = {}

        for expense in expenses:
            currency = expense.account.currency.name[-4:-1] if expense.account.currency is not None else 'empty'
            if currency in total_expenses:
                total_expenses[currency] += expense.amount
            else:
                total_expenses[currency] = expense.amount
        
        total_expenses = dict(sorted(total_expenses.items()))
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.EXPENSES', total_expenses)

    @staticmethod
    @api_view(['GET'])
    def get_total_expenses_from_month_by_category(request: HttpRequest, category_id: str):
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            category = FinanceCategoryService(user).get_category_by_id(category_id)
        except FinanceCategory.DoesNotExist as ex:
            logger.error(f"Error in get_total_expenses_from_month_by_category: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY')
        
        now = datetime.now()

        start_of_month = now.replace(day=1)
        end_of_month = now.replace(day=calendar.monthrange(now.year, now.month)[1])

        expenses = FinanceExpenseService(user).get_expenses_for_user_by_dates_ranges_and_category(start_of_month, end_of_month, category)

        total_expenses = 0

        for expense in expenses:
            total_expenses += expense.amount

        category_name = expenses[0].category.name if len(expenses) > 0 else ''

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.EXPENSES', { 'category_name': category_name, 'total_expenses': total_expenses })

class FinanceExpensePut:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['PUT'])
    def change_expenses_category_on_delete(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            user = get_user_by_id(request.user.id)

            old_category = FinanceCategoryService(user).get_category_by_id(data.get('old_category_id'))
            new_category = FinanceCategoryService(user).get_category_by_id(data.get('new_category_id'))

            FinanceExpenseService(user).update_expenses_category_by_category(old_category, new_category)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in change_expenses_category_on_delete: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in change_expenses_category_on_delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
        return Response({'detail': '__RESPONSE__.SUCCESS.UPDATED.EXPENSES_CATEGORY'}, status=200)

    @staticmethod
    @api_view(['PUT'])
    def change_expenses_category(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)
            
            user = get_user_by_id(request.user.id)
            category = FinanceCategoryService(user).get_category_by_id(data.get('category_id'))
            ids_list = data.get('ids_list')

            FinanceExpenseService(user).update_expenses_category_by_ids(category, ids_list)
        except json.JSONDecodeError as ex:
            logger.error(f"Error in change_expenses_category: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in change_expenses_category: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
        return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.EXPENSES_CATEGORY'}, status=200)

    @staticmethod
    @api_view(['PUT'])
    def change_expenses_account_on_delete(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            user = get_user_by_id(request.user.id)
            old_account = FinanceAccountService(user).get_account_by_id(data.get('old_account_id'))
            new_account = FinanceAccountService(user).get_account_by_id(data.get('new_account_id'))

            FinanceExpenseService(user).update_expenses_account_by_account(old_account, new_account)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in change_expenses_account_on_delete: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in change_expenses_account_on_delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
        return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.EXPENSES_ACCOUNT'}, status=200)

    @staticmethod
    @api_view(['PUT'])
    def change_expenses_account(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            user = get_user_by_id(request.user.id)
            account = FinanceAccountService(user).get_account_by_id(data.get('account_id'))
            ids_list = data.get('ids_list')

            FinanceExpenseService(user).update_expenses_account_by_ids(account, ids_list)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in change_expenses_account: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in change_expenses_account: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
        return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.EXPENSES_ACCOUNT'}, status=200)

@method_decorator(csrf_exempt, name='dispatch')
class FinanceExpenseView(APIView):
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
                expenses = FinanceExpenseService(user).get_expenses_for_user_by_dates_ranges(date_from, date_to, order_fields=order_fields)
            else:
                account = FinanceAccountService(user).get_account_by_name(account_name)
                expenses = FinanceExpenseService(user).get_expenses_for_user_by_dates_ranges_and_account(date_from, date_to, account, order_fields)
        except FinanceAccount.DoesNotExist as ex:
            logger.error(f"Error in FinanceExpenseView get: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT')
        except FinanceExpense.DoesNotExist as ex:
            logger.error(f"Error in FinanceExpenseView get: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.EXPENSE')

        expenses_list = [
            {
                'id': expense.id,
                'description': expense.description,
                'category': expense.category.name,
                'categoryColor': expense.category.color,
                'amount': f'{expense.amount} {expense.account.currency.symbol}' if expense.account.currency is not None else f'{expense.amount} ',
                'date': expense.date,
            }
            for expense in expenses
        ]

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.EXPENSES',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    expenses_list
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
            
            if not user_id or not category_id or not amount or not date or not description or not account_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_CAT_AMOUNT_DESC_ACC_DATE'}, status=400)

            try:
                user = get_user_by_id(user_id)
                category = FinanceCategoryService(user).get_category_by_id(category_id)
                account = FinanceAccountService(user).get_account_by_id(account_id)
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceExpenseView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=404)
            except FinanceExpense.DoesNotExist as ex:
                logger.error(f"Error in FinanceExpenseView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT'}, status=404)

            expense = FinanceExpenseService(user).create_expense_for_user(description, category, amount, date, account)

            now = datetime.now()

            start_of_month = now.replace(day=1)
            end_of_month = now.replace(day=calendar.monthrange(now.year, now.month)[1])

            expenses = FinanceExpenseService(user).get_expenses_for_user_by_dates_ranges_and_category(start_of_month, end_of_month, category)

            total_expenses = 0

            for expense in expenses:
                total_expenses += expense.amount

            budget_crossed = FinanceBudgetService(user).check_if_expenses_over_budget(category, float(total_expenses)+float(amount))

            if (budget_crossed):
                UserNotificationService(user).create_notification('budget_limit_exceeded', category.name)

            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.EXPENSE', 'expense_id': expense.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceExpenseView post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            user = get_user_by_id(request.user.id)
            
            expense_id = data.get('id')

            description = data.get('description')
            amount = data.get('amount')
            date = data.get('date')
            category_id = data.get('category')
            account_id = data.get('account')

            if not amount or not date or not category_id or not account_id or not description:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.AMOUNT_DATE_CAT_ID_DESC_ACC_ID'}, status=404)

            try:
                expense = FinanceExpenseService(user).get_expense_by_id(expense_id)
                category = FinanceCategoryService(user).get_category_by_id(category_id)
                account = FinanceAccountService(user).get_account_by_id(account_id)
            except FinanceExpense.DoesNotExist as ex:
                logger.error(f"Error in FinanceExpenseView put: {str(ex)}")
                return Response ({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.EXPENSE'})
            
            expense = FinanceExpenseService.update_expense_for_user(expense, description, amount, date, category, account)
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.EXPENSE', 'expense_id': expense.id})

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceExpenseView put: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in FinanceExpenseView put: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
    def delete(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            expense_id = request.GET.get('expense_id')
            user = get_user_by_id(request.user.id)

            if not expense_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.EXPENSE_ID'}, status=400)

            success = FinanceExpenseService(user).delete_expense_by_id(expense_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.EXPENSE'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.EXPENSE'}, status=200)

        except Exception as ex:
            logger.error(f"Error in FinanceExpenseView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)