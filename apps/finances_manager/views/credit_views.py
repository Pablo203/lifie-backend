import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import FinanceCredit, FinanceCategory, FinanceAccount

from ..serializers.serializers import FinanceCreditSerializer

from ..services.credit_services import FinanceCreditService, FinanceCreditPaymentService
from ..services.account_services import FinanceAccountService
from ..services.category_services import FinanceCategoryService
from ...user_profile.services.notification_services import UserNotificationService
from ...utils.services import get_user_by_id, ResponseService
import logging

logger = logging.getLogger('lifie_backend')

class FinanceCreditGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_credit_from_user_by_id(request: HttpRequest, credit_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            credit = FinanceCreditService(user).filter_credit_by_id(credit_id)
        except FinanceCredit.DoesNotExist as ex:
            logger.error(f"Error in get_credit_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CREDIT')
        
        serializer_data = FinanceCreditSerializer(credit, many=True).data

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CREDIT', serializer_data)
    
    @staticmethod
    @api_view(['GET'])
    def get_days_of_month(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        days_of_month = [
            {'id': str(i), 'name': str(i)}
            for i in range(1, 32)
        ]
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.DAYS_OF_MONTH', days_of_month)
    
    @staticmethod
    @api_view(['GET'])
    def get_user_credit_details(request: HttpRequest, credit_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user_id = request.user.id
            user = get_user_by_id(user_id)
            finance_credit_service = FinanceCreditService(user)
            credit = finance_credit_service.get_credit_by_id(credit_id)
        except FinanceCredit.DoesNotExist as ex:
            logger.error(f"Error in get_user_credit_details: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CREDIT')
        
        credits_payments = finance_credit_service.get_credit_payments(credit)

        total_amount_paid = 0

        for payment in credits_payments:
            total_amount_paid += payment.expense.amount

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CREDIT', total_amount_paid)
    
    @staticmethod
    @api_view(['GET'])
    def get_credits_data(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET

        credits_ids = request_data.get('credits_ids').split(', ')
        user = get_user_by_id(request.user.id)

        credits = FinanceCreditService(user).filter_credits_for_user_by_id(credits_ids)

        credits_data = [
            {
                'id': credit.id,
                'paid_for_month': credit.is_paid_for_month
            }
            for credit in credits
        ]
        
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CREDIT', credits_data)

    
class FinanceCreditPut:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['PUT'])
    def mark_credits_as_paid_for_month(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)
            user = get_user_by_id(request.user.id)

            credits_ids = data.get('credits_ids')
            credits_paid = FinanceCreditService(user).mark_credits_as_paid(credits_ids)
            if len(credits_paid) > 0:
                UserNotificationService(user).create_notification('created_expense_from_credit')
            FinanceCreditService(user).delete_paid_credits(credits_ids)
        except json.JSONDecodeError as ex:
            logger.error(f"Error in mark_credits_as_paid_for_month: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in mark_credits_as_paid_for_month: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
        return Response({'detail': '__RESPONSE__.SUCCESS.UPDATED.CREDITS', 'data': len(credits_paid)}, status=200)

@method_decorator(csrf_exempt, name='dispatch')
class FinanceCreditView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        user = get_user_by_id(request.user.id)

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')
        
        credits = FinanceCreditService(user).get_credits_for_user(order_fields)

        credits_list = [
            {
                'id': credit.id,
                'name': credit.name,
                'amount': credit.amount,
                'payments_left': credit.payments_left,
                'account': credit.account.name,
                'category': credit.category.name,
                'day_of_month': credit.day_of_month_to_charge,
                'is_paid_for_month': credit.is_paid_for_month
            }
            for credit in credits
        ]
        
        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.CREDITS',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    credits_list
                                                )

    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode('utf-8'))

            user_id = request.user.id
            account_id = data.get('account')
            category_id = data.get('category')
            amount = data.get('amount')
            name = data.get('name')
            payments_left = data.get('payments_left')
            day_of_month = data.get('day_of_month')

            if not user_id or not account_id or not category_id or not amount or not name or not payments_left:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_ACC_CAT_AMOUNT_NAME_PAY_LEFT'}, status=400)

            try:
                user = get_user_by_id(user_id)
                account = FinanceAccountService(user).get_account_by_id(account_id)
                category = FinanceCategoryService(user).get_category_by_id(category_id)
            except FinanceAccount.DoesNotExist as ex:
                logger.error(f"Error in FinanceCreditView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT'}, status=400)
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceCreditView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=400)
            
            credit = FinanceCreditService(user).create_credit_for_user(amount, name, payments_left, account, category, day_of_month)
            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.CREDIT', 'credit_id': credit.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceCreditView post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)


    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode('utf-8'))

            credit_id = data.get('id')

            account_id = data.get('account')
            category_id = data.get('category')
            amount = data.get('amount')
            name = data.get('name')
            payments_left = data.get('payments_left')
            day_of_month = data.get('day_of_month_to_charge')

            if not account_id or not category_id or not amount or not name or not payments_left:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.ACC_CAT_AMOUNT_NAME_PAY_LEFT'}, status=400)

            try:
                user = get_user_by_id(request.user.id)
                credit = FinanceCreditService(user).get_credit_by_id(credit_id)
                account = FinanceAccountService(user).get_account_by_id(account_id)
                category = FinanceCategoryService(user).get_category_by_id(category_id)
            except FinanceAccount.DoesNotExist as ex:
                logger.error(f"Error in FinanceCreditView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT'}, status=400)
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceCreditView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=400)
            
            credit = FinanceCreditService.update_credit_for_user(credit, amount, name, payments_left, account, category, day_of_month)
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.CREDIT', 'credit_id': credit.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceCreditView put: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)

    def delete(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            credit_id = request.GET.get('credit_id')

            if not credit_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CREDIT_ID'}, status=400)
            
            user = get_user_by_id(request.user.id)
            success = FinanceCreditService(user).delete_credit_by_id(credit_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CREDIT'}, status=404)
            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.CREDIT'}, status=200)
        except Exception as ex:
            logger.error(f"Error in FinanceCreditView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)
        
@method_decorator(csrf_exempt, name='dispatch')
class FinanceCreditPaymentView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        credit_id = request_data.get('credit_id')

        try:
            user = get_user_by_id(request.user.id)
            credit = FinanceCreditService(user).get_credit_by_id(credit_id)
        except FinanceCredit.DoesNotExist as ex:
            logger.error(f"Error in FinanceCreditPaymentView get: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CREDIT')

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')
        
        credit_payments = FinanceCreditPaymentService(user).get_credit_payments_for_user(credit, order_fields)

        credit_payments_list = [
            {
                'id': payment.id,
                'amount': payment.expense.amount,
                'date': payment.date_of_payment
            }
            for payment in credit_payments
        ]

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        if is_mobile:
            return Response({
                'status': 200,
                'statusText': 'Success',
                'message': '__RESPONSES__.FETCHED.CREDIT_PAYMENTS',
                'errorMessage': '',
                'data': credit_payments_list,
                'pagination': {
                    'current_page': 1,
                    'total_pages': 1,
                    'total_items': len(credit_payments_list),
                    'items_per_page': len(credit_payments_list),
                    'has_next': False,
                    'has_previous': False
                }
            })

        page = request_data.get('page', 1)
        per_page = request_data.get('per_page', 10)

        paginator = Paginator(credit_payments_list, per_page)

        try:
            credit_payments_page = paginator.page(page)
        except PageNotAnInteger:
            credit_payments_page = paginator.page(1)
        except EmptyPage:
            credit_payments_page = paginator.page(paginator.num_pages)

        return Response({
                'status': 200,
                'statusText': 'Success',
                'message': '__RESPONSES__.FETCHED.CREDIT_PAYMENTS',
                'errorMessage': '',
                'data': credit_payments_page.object_list,
                'pagination': {
                    'current_page': credit_payments_page.number,
                    'total_pages': paginator.num_pages,
                    'total_items': paginator.count,
                    'items_per_page': paginator.per_page,
                    'has_next': credit_payments_page.has_next(),
                    'has_previous': credit_payments_page.has_previous()
                }
            })