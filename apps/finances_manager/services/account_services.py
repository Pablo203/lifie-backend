from ..models import FinanceAccount, FinanceExpense, FinanceIncome, FinanceAccountsTransfer
from django.contrib.auth.models import User
import logging

logger = logging.getLogger('lifie_backend')

class FinanceAccountService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_accounts_for_user(self, order_fields: list[str] | None = None) -> list[FinanceAccount]:
        logger.info(f'Fetch accounts for user {self.user}')
        query = FinanceAccount.objects.filter(user=self.user)

        if order_fields is not None:
            return query.order_by(*order_fields)
        return query
    
    def filter_account_by_id(self, account_id: str) -> list[FinanceAccount]:
        logger.info(f'Filter account by id for user {self.user}')
        return FinanceAccount.objects.filter(id=account_id, user=self.user)
    
    def get_accounts_state(self) -> float:
        user_accounts = FinanceAccount.objects.filter(user=self.user, exclude_from_total_balance=False)

        total_expenses = 0
        total_incomes = 0

        for account in user_accounts:
            expenses = FinanceExpense.objects.filter(user=self.user, account=account)
            incomes = FinanceIncome.objects.filter(user=self.user, account=account)

            for expense in expenses:
                total_expenses += expense.amount
            
            for income in incomes:
                total_incomes += income.amount

        return total_incomes - total_expenses
    
    def get_account_by_id(self, account_id: str) -> FinanceAccount:
        logger.info(f'Get account by id for user {self.user}')
        return FinanceAccount.objects.get(id=account_id, user=self.user)
    
    def get_account_by_name(self, account_name: str) -> FinanceAccount:
        logger.info(f'Get account by name for user {self.user}')
        return FinanceAccount.objects.get(user=self.user, name=account_name)
    
    def get_excluded_accounts(self) -> list[FinanceAccount]:
        logger.info(f'Get excluded accounts for user {self.user}')
        return FinanceAccount.objects.filter(user=self.user, exclude_from_total_balance=True)
    
    def change_exclude_from_total_balance_value(self, accounts_ids: list[str]) -> None:
        logger.info(f'Change exclude from total balance in accounts for user {self.user}')
        accounts = FinanceAccount.objects.filter(user=self.user, id__in=accounts_ids)
        for account in accounts:
            account.exclude_from_total_balance = not account.exclude_from_total_balance
            account.save()

    def get_account_state(self, account: FinanceAccount) -> float:
        expenses = FinanceExpense.objects.filter(user=self.user, account=account)
        incomes = FinanceIncome.objects.filter(user=self.user, account=account)
        transfers_from = FinanceAccountsTransfer.objects.filter(user=self.user, from_account=account)
        transfers_to = FinanceAccountsTransfer.objects.filter(user=self.user, to_account=account)

        total_expenses = 0
        total_incomes = 0

        for expense in expenses:
            total_expenses += expense.amount
        
        for transfer_from in transfers_from:
            total_expenses += transfer_from.amount

        for income in incomes:
            total_incomes += income.amount

        for transfer_to in transfers_to:
                total_incomes += transfer_to.amount

        return total_incomes - total_expenses

    def create_account_for_new_user(self, lang: str) -> FinanceAccount:
        logger.info(f'Create account for new user {self.user}')
        account_name = 'Konto główne'
        if lang == 'en':
            account_name = 'General Account'
        return FinanceAccount.objects.create(user=self.user, name=account_name, color='rgb(192, 192, 192)')

    def create_account_for_user(
        self,
        name: str,
        exclude_from_total_balance: bool,
        color: str
    ) -> FinanceAccount:
        logger.info(f'Create account for user {self.user}')
        return FinanceAccount.objects.create(
            user=self.user,
            name=name,
            exclude_from_total_balance=exclude_from_total_balance,
            color=color
        )

    @staticmethod
    def update_account_for_user(
        account: FinanceAccount,
        name: str,
        exclude_from_total_balance: bool,
        color: str
    ) -> FinanceAccount:
        logger.info(f'Update account for user {account.user.username}')
        account.name = name
        account.exclude_from_total_balance = exclude_from_total_balance
        account.color = color
        account.save()
        return account

    def delete_account_by_id(self, account_id: str) -> bool:
        logger.info(f'Delete account for user {self.user}')
        try:
            account = FinanceAccount.objects.get(id=account_id, user=self.user)
            account.delete()
            return True
        except FinanceAccount.DoesNotExist:
            return False
