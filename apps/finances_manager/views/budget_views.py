import calendar
from datetime import datetime
import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import FinanceCategory, FinanceBudget

from ..serializers.serializers import FinanceBudgetSerializer

from ..services.budget_services import FinanceBudgetService, FinanceBudgetHistoryService
from ..services.category_services import FinanceCategoryService
from ..services.expense_service import FinanceExpenseService
from ...utils.services import get_user_by_id, ResponseService
import logging

logger = logging.getLogger('lifie_backend')

class FinanceBudgetGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_budget_from_user_by_id(request: HttpRequest, budget_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            budget = FinanceBudgetService(user).get_budget_by_id(budget_id)
        except FinanceBudget.DoesNotExist as ex:
            logger.error(f"Error in get_budget_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.BUDGET')

        serializer_data = FinanceBudgetSerializer(budget, many=True).data
        return ResponseService().get_success_response('__RESPONSES__.SUCCESS.FETCHED.BUDGET', serializer_data)

    @staticmethod
    @api_view(['GET'])
    def get_budget_from_user_by_category_id(request: HttpRequest, category_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            category = FinanceCategoryService(user).get_category_by_id(category_id)
            budget = FinanceBudgetService(user).filter_budget_for_category(category)

        except FinanceBudget.DoesNotExist as ex:
            logger.error(f"Error in get_budget_from_user_by_category_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.BUDGET')
    
        serializer_data = FinanceBudgetSerializer(budget, many=True).data
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.BUDGET', serializer_data)
    
    @staticmethod
    @api_view(['GET'])
    def check_if_budget_is_exceeded(request: HttpRequest, category_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        data_to_return = {'is_exceeded': False, 'category_name': ''}
        
        try:
            user = get_user_by_id(request.user.id)
            category = FinanceCategoryService(user).get_category_by_id(category_id)
            budget = FinanceBudgetService(user).get_budget_for_category(category)
            now = datetime.now()
            start_of_month = now.replace(day=1)
            end_of_month = now.replace(day=calendar.monthrange(now.year, now.month)[1])

            expenses = FinanceExpenseService(user).get_expenses_for_user_by_dates_ranges_and_category(start_of_month, end_of_month, category)
        except FinanceBudget.DoesNotExist as ex:
            logger.error(f"Error in get_budget_from_user_by_category_id: {str(ex)}")
            return ResponseService().get_success_response('__RESPONSES__.FETCHED.BUDGET', data_to_return)

        total_expenses = 0

        for expense in expenses:
            total_expenses += expense.amount

        data_to_return['is_exceeded'] = total_expenses > budget.amount
        data_to_return['category_name'] = category.name
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.BUDGET', data_to_return)


@method_decorator(csrf_exempt, name='dispatch')
class FinanceBudgetView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        user = get_user_by_id(request.user.id)

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        budgets = FinanceBudgetService(user).get_budgets_for_user(order_fields)

        today = datetime.today()
        year, month = today.year, today.month
        first_day = datetime(year, month, 1)
        last_day = datetime(year, month, calendar.monthrange(year, month)[1])
        
        
        budgets_list = []

        for budget in budgets:
            expenses = FinanceExpenseService(user).get_expenses_for_user_by_dates_ranges_and_category(first_day, last_day, budget.category)
            total_expenses = 0
            for expense in expenses:
                total_expenses += expense.amount

            percentage = 0
            if total_expenses != 0 and budget.amount != 0:
                percentage = round((total_expenses / budget.amount) * 100, 1)

            budgets_list.append({
                'id': budget.id,
                'category': budget.category.name,
                'amount': budget.amount,
                'progress': percentage
            })

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.BUDGETS',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    budgets_list
                                                )
    
    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            category_id = data.get('category')
            amount = data.get('amount')
            
            if not user_id or not category_id or not amount:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_CAT_AMOUNT'}, status=400)

            try:
                user = get_user_by_id(user_id)
                category = FinanceCategoryService(user).get_category_by_id(category_id)
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceBudgetView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=404)

            budget = FinanceBudgetService(user).create_budget_for_user(amount, category)
            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.BUDGET', 'budget_id': budget.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceBudgetView post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)
            
            budget_id = data.get('id')

            amount = data.get('amount')
            category_id = data.get('category')

            if not amount or not category_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.AMOUNT_CATEGORY_ID'}, status=404)

            try:
                user = get_user_by_id(request.user.id)
                budget = FinanceBudget.objects.get(id=budget_id)
                category = FinanceCategoryService(user).get_category_by_id(category_id)
            except FinanceBudget.DoesNotExist as ex:
                logger.error(f"Error in FinanceBudgetView put: {str(ex)}")
                return Response ({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.BUDGET'})
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceBudgetView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=404)
            
            budget = FinanceBudgetService.update_budget_for_user(budget, amount, category)
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.BUDGET', 'budget_id': budget.id})

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceBudgetView put: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in FinanceBudgetView put: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
    
    def delete(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            budget_id = request.GET.get('budget_id')

            if not budget_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.BUDGET_ID'}, status=400)
            user = get_user_by_id(request.user.id)
            success = FinanceBudgetService(user).delete_budget_by_id(budget_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.BUDGET'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.BUDGET'}, status=200)

        except Exception as ex:
            logger.error(f"Error in FinanceBudgetView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
@method_decorator(csrf_exempt, name='dispatch')
class FinanceBudgetHistoryGet(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        budget_id = request_data.get('budget_id')
        try:
            user = get_user_by_id(request.user.id)
            budget = FinanceBudgetService(user).get_budget_by_id(budget_id)[0]
        except FinanceBudget.DoesNotExist as ex:
            logger.error(f"Error in get_budget_history_for_budget: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.BUDGET')

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        budgets_history = FinanceBudgetHistoryService(user).get_budget_histories_for_user(budget, order_fields)
        
        budgets_list = []

        for budget in budgets_history:
            year, month = budget.year, budget.month
            first_day = datetime(year, month, 1)
            last_day = datetime(year, month, calendar.monthrange(year, month)[1])


            expenses = FinanceExpenseService(user).get_expenses_for_user_by_dates_ranges_and_category(first_day, last_day, budget.category)
            total_expenses = 0
            for expense in expenses:
                total_expenses += expense.amount

            percentage = 0
            if total_expenses != 0 and budget.amount != 0:
                percentage = round((total_expenses / budget.amount) * 100, 1)

            budgets_list.append({
                'id': budget.id,
                'date': f'{str(month).zfill(2)}-{year}',
                'category': budget.category.name,
                'amount': budget.amount,
                'progress': percentage
            })

        if order_fields is None:
            budgets_list = sorted(budgets_list, key=lambda x: tuple(map(int, x["date"].split("-")))[::-1], reverse=True)

    
        page = request_data.get('page', 1)
        per_page = request_data.get('per_page', 10)

        paginator = Paginator(budgets_list, per_page)

        try:
            budgets_page = paginator.page(page)
        except PageNotAnInteger:
            budgets_page = paginator.page(1)
        except EmptyPage:
            budgets_page = paginator.page(paginator.num_pages)

        return Response({
                'status': 200,
                'statusText': 'Success',
                'message': '__RESPONSES__.SUCCESS.FETCHED.BUDGETS',
                'errorMessage': '',
                'data': budgets_page.object_list,
                'pagination': {
                    'current_page': budgets_page.number,
                    'total_pages': paginator.num_pages,
                    'total_items': paginator.count,
                    'items_per_page': paginator.per_page,
                    'has_next': budgets_page.has_next(),
                    'has_previous': budgets_page.has_previous()
                }
            })