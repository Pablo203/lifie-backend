import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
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
    def get_user_account_transfer_by_id(request, account_transfer_id: str) -> Response:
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
    def get(self, request) -> Response:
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
                'amount': account_transfer.amount,
                'date_of_transfer': account_transfer.date_of_transfer,
            }
            for account_transfer in accounts_transfers
        ]

        logger.info(accounts_transfers_list)

        page = request_data.get('page', 1)
        per_page = request_data.get('per_page', 10)

        paginator = Paginator(accounts_transfers_list, per_page)

        try:
            accounts_transfers_page = paginator.page(page)
        except PageNotAnInteger:
            accounts_transfers_page = paginator.page(1)
        except EmptyPage:
            accounts_transfers_page = paginator.page(paginator.num_pages)
        
        return Response({
                'status': 200,
                'statusText': 'Success',
                'message': '__RESPONSES__.FETCHED.ACCOUNT_TRANSFER',
                'errorMessage': '',
                'data': accounts_transfers_page.object_list,
                'pagination': {
                    'current_page': accounts_transfers_page.number,
                    'total_pages': paginator.num_pages,
                    'total_items': paginator.count,
                    'items_per_page': paginator.per_page,
                    'has_next': accounts_transfers_page.has_next(),
                    'has_previous': accounts_transfers_page.has_previous()
                }
            })
    
    def post(self, request) -> Response:
        try:
            logger.info(f'User {request.user} accessed {request.path}')
            data = json.loads(request.body.decode('utf-8'))

            user_id = request.user.id

            date_of_transfer = data.get('date_of_transfer')
            amount = data.get('amount')
            from_account_id = data.get('from_account')
            to_account_id = data.get('to_account')

            if not user_id or not date_of_transfer or not amount or not from_account_id or not to_account_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_DATE_OF_TRANSFER_AMOUNT_FROM_ACC_TO_ACC'}, status=400)

            user = get_user_by_id(user_id)
            finance_account_service = FinanceAccountService(user)
            from_account = finance_account_service.get_account_by_id(from_account_id)
            to_account = finance_account_service.get_account_by_id(to_account_id)

            account_transfer = FinanceAccountsTransferService(user).create_account_transfer_for_user(
                date_of_transfer,
                amount,
                from_account,
                to_account
            )

            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.ACCOUNT_TRANSFER', 'account_transfer_id': account_transfer.id}, status=201)
        except json.JSONDecodeError as ex:
            logger.error(f'Error in FinanceAccountsTransfer post: {str(ex)}')
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request) -> Response:
        try:
            logger.info(f"User {request.user} accessed {request.path}")
            data = json.loads(request.body)
            logger.info(data)
            account_transfer_id = data.get('id')
            date_of_transfer = data.get('date_of_transfer')
            amount = data.get('amount')
            from_account_id = data.get('from_account')
            to_account_id = data.get('to_account')

            if not account_transfer_id or not date_of_transfer or not amount or not from_account_id or not to_account_id:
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
                amount,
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

    
    def delete(self, request) -> Response:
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
