import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..serializers.serializers import FinanceReccuringExpenseSerializer

from ..models import FinanceReccuringExpense, FinanceAccount, FinanceCategory

from ...utils.services import get_user_by_id, ResponseService
from ..services.category_services import FinanceCategoryService
from ..services.account_services import FinanceAccountService
from ..services.reccuring_expense_services import FinanceReccuringExpenseService
import logging

logger = logging.getLogger('lifie_backend')

class FinanceReccuringExpenseGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_reccuring_expense_from_user_by_id(request, reccuring_expense_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            reccuring_expense = FinanceReccuringExpenseService(user).filter_reccuring_expenses_by_id(reccuring_expense_id)
        except FinanceReccuringExpense.DoesNotExist as ex:
            logger.error(f"Error in get_reccuring_expense_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.RECCURING_EXPENSE')
        
        serializer_data = FinanceReccuringExpenseSerializer(reccuring_expense, many=True).data

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.RECCURING_EXPENSE', serializer_data)

@method_decorator(csrf_exempt, name='dispatch')
class FinanceReccuringExpenseView(APIView):
    def get(self, request) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        user = get_user_by_id(request.user.id)

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        reccuring_expenses = FinanceReccuringExpenseService(user).get_reccuring_expenses_for_user(order_fields)

        reccuring_expenses_list = [
            {
                'id': reccuring_expense.id,
                'name': reccuring_expense.name,
                'amount': reccuring_expense.amount,
                'account': reccuring_expense.account.name,
                'category': reccuring_expense.category.name,
                'day_of_month': reccuring_expense.day_of_month_to_charge,
                'is_active': reccuring_expense.is_active
            }
            for reccuring_expense in reccuring_expenses
        ]

        page = request_data.get('page', 1)
        per_page = request_data.get('per_page', 10)

        paginator = Paginator(reccuring_expenses_list, per_page)

        try:
            reccuring_expenses_page = paginator.page(page)
        except PageNotAnInteger:
            reccuring_expenses_page = paginator.page(1)
        except EmptyPage:
            reccuring_expenses_page = paginator.page(paginator.num_pages)

        return Response({
            'status': 200,
                'statusText': 'Success',
                'message': '__RESPONSES__.FETCHED.RECCURING_EXPENSE',
                'errorMessage': '',
                'data': reccuring_expenses_page.object_list,
                'pagination': {
                    'current_page': reccuring_expenses_page.number,
                    'total_pages': paginator.num_pages,
                    'total_items': paginator.count,
                    'items_per_page': paginator.per_page,
                    'has_next': reccuring_expenses_page.has_next(),
                    'has_previous': reccuring_expenses_page.has_previous()
                }
        })

    def post(self, request) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            account_id = data.get('account')
            category_id = data.get('category')
            amount = data.get('amount')
            name = data.get('name')
            day_of_month = data.get('day_of_month')

            if not user_id or not account_id or not category_id or not amount or not name or not day_of_month:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_ACC_CAT_AMOUNT_NAME_DAY_OF_MONTH'})
            
            try:
                user = get_user_by_id(user_id)
                account = FinanceAccountService(user).get_account_by_id(account_id)
                category = FinanceCategoryService(user).get_category_by_id(category_id)
            except FinanceAccount.DoesNotExist as ex:
                logger.error(f"Error in FinanceReccuringExpenseView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT'}, status=400)
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceReccuringExpenseView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=400)
            
            reccuring_expense = FinanceReccuringExpenseService(user).create_reccuring_expense_for_user(amount, name, account, category, day_of_month)

            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.RECCURING_EXPENSE', 'reccuring_expense_id': reccuring_expense.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceReccuringExpenseView post: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            reccuring_expense_id = data.get('id')

            account_id = data.get('account')
            category_id = data.get('category')
            amount = data.get('amount')
            name = data.get('name')
            day_of_month = data.get('day_of_month_to_charge')
            is_active = data.get('is_active')

            if not account_id or not category_id or not amount or not name or not day_of_month:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.ACC_CAT_AMOUNT_NAME_DAY_OF_MONTH'})
            
            try:
                user = get_user_by_id(request.user.id)
                reccuring_expense = FinanceReccuringExpenseService(user).get_reccuring_expense_by_id(reccuring_expense_id)
                account = FinanceAccountService(user).get_account_by_id(account_id)
                category = FinanceCategoryService(user).get_category_by_id(category_id)
            except FinanceAccount.DoesNotExist as ex:
                logger.error(f"Error in FinanceReccuringExpenseView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT'}, status=400)
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceReccuringExpenseView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=400)
            
            reccuring_expense = FinanceReccuringExpenseService.update_reccuring_expenses_for_user(reccuring_expense, amount, name, account, category, day_of_month, is_active)
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.RECCURING_EXPENSE', 'reccuring_expense_id': reccuring_expense.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceReccuringExpenseView put: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def delete(self, request) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            reccuring_expense_id = request.GET.get('reccuring_expense_id')

            if not reccuring_expense_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.RECCURING_EXPENSE_ID'}, status=400)
        
            user = get_user_by_id(request.user.id)
            success = FinanceReccuringExpenseService(user).delete_reccuring_expense_by_id(reccuring_expense_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.RECCURING_EXPENSE'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.RECCURING_EXPENSE'}, status=200)
        except Exception as ex:
            logger.error(f"Error in FinanceReccuringExpenseView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)