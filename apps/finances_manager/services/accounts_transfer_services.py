from ..models import FinanceAccountsTransfer, FinanceAccount
from django.contrib.auth.models import User
import logging
from datetime import datetime

logger = logging.getLogger('lifie_backend')

class FinanceAccountsTransferService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_accounts_tranfers_for_user(
            self,
            date_from: datetime,
            date_to: datetime,
            order_fields: list[str] | None = None
        ) -> list[FinanceAccountsTransfer]:
        logger.info(f'Fetch accounts transfers for user {self.user}')
        query = FinanceAccountsTransfer.objects.filter(user=self.user, date_of_transfer__range=[date_from, date_to])

        if order_fields is None:
            return query.order_by('-date_of_transfer')

        return query.order_by(*order_fields)
    
    def filter_account_transfer_by_id(self, account_transfer_id: str) -> list[FinanceAccountsTransfer]:
        logger.info(f'Filter account transfer by id for user {self.user}')
        return FinanceAccountsTransfer.objects.filter(id=account_transfer_id, user=self.user)
    
    def get_account_transfer_by_id(self, account_transfer_id: str) -> FinanceAccountsTransfer:
        logger.info(f'Get account transfer by id for user {self.user}')
        return FinanceAccountsTransfer.objects.get(id=account_transfer_id, user=self.user)
    
    def create_account_transfer_for_user(
        self,
        date_of_transfer: datetime,
        amount_from: float,
        amount_to: float,
        from_account: FinanceAccount,
        to_account: FinanceAccount,
    ) -> FinanceAccountsTransfer:
        logger.info(f'Create account transfer for user {self.user}')
        return FinanceAccountsTransfer.objects.create(
            user=self.user,
            date_of_transfer=date_of_transfer,
            amount_from=amount_from,
            amount_to=amount_to,
            from_account=from_account,
            to_account=to_account
        )
    
    @staticmethod
    def update_account_transfer_for_user(
        account_transfer: FinanceAccountsTransfer,
        date_of_transfer: datetime,
        amount_from: float,
        amount_to: float,
        from_account: FinanceAccount,
        to_account: FinanceAccount,
    ) -> FinanceAccountsTransfer:
        logger.info(f'Update account transfer for user {account_transfer.user.username}')
        account_transfer.date_of_transfer = date_of_transfer
        account_transfer.amount_from = amount_from
        account_transfer.amount_to = amount_to
        account_transfer.from_account = from_account
        account_transfer.to_account = to_account
        account_transfer.save()
        
        return account_transfer

    def delete_account_transfer_by_id(self, account_transfer_id: str) -> bool:
        logger.info(f'Delete account transfer for user {self.user}')
        try:
            account_transfer = FinanceAccountsTransfer.objects.get(id=account_transfer_id, user=self.user)
            account_transfer.delete()
            return True
        except FinanceAccountsTransfer.DoesNotExist:
            return False