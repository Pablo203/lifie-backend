import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import FinanceAccountsTransfer

from ..serializers.serializers import FinanceAccountsTransferSerializer

from ...utils.services import get_user_by_id, ResponseService
from ..services.accounts_transfer_services import FinanceAccountsTransferService
from ..services.account_services import FinanceAccountService
import logging

logger = logging.getLogger('lifie_backend')

class FinanceAccountsTransferGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_user_account_transfer_by_id(request: HttpRequest, account_transfer_id: str) -> Response:
        logger.info(f'User {request.user} accessed {request.path}')
        try:
            user = get_user_by_id(request.user.id)
            account_transfer = FinanceAccountsTransferService(user).filter_account_transfer_by_id(account_transfer_id)
        except FinanceAccountsTransfer.DoesNotExist:
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT_TRANSFER')

        serializer_data = FinanceAccountsTransferSerializer(account_transfer, many=True).data
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.ACCOUNT_TRANSFER', serializer_data)


@method_decorator(csrf_exempt, name='dispatch')
class FinanceAccountsTransferView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET

        date_from = request_data.get('date_from')
        date_to = request_data.get('date_to')

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')
        
        user = get_user_by_id(request.user.id)

        accounts_transfers = FinanceAccountsTransferService(user).get_accounts_tranfers_for_user(
            date_from, date_to, order_fields
        )

        accounts_transfers_list = [
            {
                'id': account_transfer.id,
                'from_account': account_transfer.from_account.name,
                'to_account': account_transfer.to_account.name,
                'from_account_currency': account_transfer.from_account.currency.symbol if account_transfer.from_account.currency is not None else 'empty',
                'to_account_currency': account_transfer.to_account.currency.symbol if account_transfer.to_account.currency is not None else 'empty',
                'amount_from': account_transfer.amount_from,
                'amount_to': account_transfer.amount_to,
                'date_of_transfer': account_transfer.date_of_transfer,
            }
            for account_transfer in accounts_transfers
        ]

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.ACCOUNT_TRANSFER',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    accounts_transfers_list
                                                )

    def post(self, request: HttpRequest) -> Response:
        try:
            logger.info(f'User {request.user} accessed {request.path}')
            data = json.loads(request.body.decode('utf-8'))

            user_id = request.user.id

            date_of_transfer = data.get('date_of_transfer')
            amount_from = data.get('amount_from')
            amount_to = data.get('amount_to')
            from_account_id = data.get('from_account')
            to_account_id = data.get('to_account')

            if not user_id or not date_of_transfer or not amount_from or not from_account_id or not to_account_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_DATE_OF_TRANSFER_AMOUNT_FROM_ACC_TO_ACC'}, status=400)

            user = get_user_by_id(user_id)
            finance_account_service = FinanceAccountService(user)
            from_account = finance_account_service.get_account_by_id(from_account_id)
            to_account = finance_account_service.get_account_by_id(to_account_id)

            if (from_account.currency.symbol != to_account.currency.symbol):
                if amount_to is None or (amount_to == 0 or float(amount_to) == 0.0):
                    return Response({'detail': '__RESPONSES__.ERRORS.FINANCES.ACCOUNTS_DIFFERENT_CURRENCIES'}, status=400)

            account_transfer = FinanceAccountsTransferService(user).create_account_transfer_for_user(
                date_of_transfer,
                amount_from,
                amount_to,
                from_account,
                to_account
            )

            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.ACCOUNT_TRANSFER', 'account_transfer_id': account_transfer.id}, status=201)
        except json.JSONDecodeError as ex:
            logger.error(f'Error in FinanceAccountsTransfer post: {str(ex)}')
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request: HttpRequest) -> Response:
        try:
            logger.info(f"User {request.user} accessed {request.path}")
            data = json.loads(request.body)

            account_transfer_id = data.get('id')
            date_of_transfer = data.get('date_of_transfer')
            amount_from = data.get('amount_from')
            amount_to = data.get('amount_to')
            from_account_id = data.get('from_account')
            to_account_id = data.get('to_account')

            if not account_transfer_id or not date_of_transfer or not amount_to or not from_account_id or not to_account_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.ACC_TRANSFER_ID_DATE_OF_TRANSFER_AMOUNT_FROM_ACC_TO_ACC'}, status=400)
            
            try:
                user = get_user_by_id(request.user.id)
                account_transfer = FinanceAccountsTransferService(user).get_account_transfer_by_id(account_transfer_id)
                finance_account_service = FinanceAccountService(user)
                from_account = finance_account_service.get_account_by_id(from_account_id)
                to_account = finance_account_service.get_account_by_id(to_account_id)
            except FinanceAccountsTransfer.DoesNotExist as ex:
                logger.error(f'Error in FinanceAccountsTransferView put: {str(ex)}')
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT_TRANSFER'}, status=404)
            
            account_transfer = FinanceAccountsTransferService.update_account_transfer_for_user(
                account_transfer,
                date_of_transfer,
                amount_from,
                amount_to,
                from_account,
                to_account
            )
            
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.ACCOUNT_TRANSFER', 'account_transfer_id': account_transfer.id}, status=200)

        except json.JSONDecodeError as ex:
            logger.error(f'Error in FinanceAccountsTransferView put: {str(ex)}')
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f'Error in FinanceAccountsTransferView put: {str(ex)}')
            return Response({'detail': str(ex)}, status=400)

    
    def delete(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            account_transfer_id = request.GET.get('account_transfer_id')

            if not account_transfer_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.ACCOUNT_TRANSFER_ID'}, status=400)
            
            user = get_user_by_id(request.user.id)
            success = FinanceAccountsTransferService(user).delete_account_transfer_by_id(account_transfer_id)

            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT_TRANSFER'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.ACCOUNT_TRANSFER'}, status=200)

        except Exception as ex:
            logger.error(f"Error in FinanceAccountsTransferView delete: {str(ex)}")
