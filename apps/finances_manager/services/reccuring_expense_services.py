from ..models import FinanceReccuringExpense, FinanceAccount, FinanceCategory
from .expense_service import FinanceExpenseService
from django.contrib.auth.models import User
from datetime import datetime, timedelta
from ...user_profile.services.notification_services import UserNotificationService
from ...subscriptions.services.subscriptions_services import UserSubscriptionsService
from django.utils.timezone import now
import logging

logger = logging.getLogger('lifie_backend')

class FinanceReccuringExpenseService:
    def __init__(self, user: User) -> None:
        self.user = user

    @staticmethod
    def create_reccuring_expenses() -> None:
        logger.info(f'Create expenses from reccuring expenses')
        current_day_of_month = now()

        reccuring_expenses = FinanceReccuringExpense.objects.filter(is_active=True, day_of_month_to_charge=current_day_of_month.day)

        for reccuring_expense in reccuring_expenses:
            have_subscription = UserSubscriptionsService(reccuring_expense.user).get_user_subscriptions()[0]['finances']
            logger.info(have_subscription)
            if not have_subscription:
                continue
            FinanceExpenseService(reccuring_expense.user).create_expense_for_user(
                reccuring_expense.name,
                reccuring_expense.category,
                reccuring_expense.amount,
                datetime.now(),
                reccuring_expense.account,
                is_reccuring_expense=True
            )
            UserNotificationService(reccuring_expense.user).create_notification('reccuring_expense_created')


    def get_reccuring_expenses_for_user(self, order_fields: list[str]) -> list[FinanceReccuringExpense]:
        logger.info(f'Get reccuring expenses for user {self.user}')
        query = FinanceReccuringExpense.objects.filter(user=self.user)
        if order_fields is not None:
            return query.order_by(*order_fields)
        return query
    
    def filter_reccuring_expenses_by_id(self, reccuring_expense_id: str) -> FinanceReccuringExpense:
        logger.info(f'Filter reccuring expenses by id for user {self.user}')
        return FinanceReccuringExpense.objects.filter(id=reccuring_expense_id, user=self.user)
    
    def get_reccuring_expense_by_id(self, reccuring_expense_id: str) -> FinanceReccuringExpense:
        logger.info(f'Get reccuring expense by id for user {self.user}')
        return FinanceReccuringExpense.objects.get(id=reccuring_expense_id, user=self.user)

    def create_reccuring_expense_for_user(
        self,
        amount: float,
        name: str,
        account: FinanceAccount,
        category: FinanceCategory,
        day_of_month: int
    ) -> FinanceReccuringExpense:
        logger.info(f'Create reccuring expense for user {self.user}')
        return FinanceReccuringExpense.objects.create(
            user=self.user,
            amount=amount,
            name=name,
            account=account,
            category=category,
            day_of_month_to_charge=day_of_month
        )
    
    @staticmethod
    def update_reccuring_expenses_for_user(
        reccuring_expense: FinanceReccuringExpense,
        amount: float,
        name: str,
        account: FinanceAccount,
        category: FinanceCategory,
        day_of_month: int,
        is_active: bool
    ) -> FinanceReccuringExpense:
        logger.info(f'Update reccuring expense for user {reccuring_expense.user}')
        is_active = False if is_active == 'false' else True
        reccuring_expense.amount = amount
        reccuring_expense.name = name
        reccuring_expense.account = account
        reccuring_expense.category = category
        reccuring_expense.day_of_month_to_charge = day_of_month
        reccuring_expense.is_active = is_active
        reccuring_expense.save()
        return reccuring_expense

    def delete_reccuring_expense_by_id(self, reccuring_expense_id: str) -> bool:
        logger.info(f'Delete reccuring expense by id for user {self.user}')
        try:
            reccuring_expense = FinanceReccuringExpense.objects.get(id=reccuring_expense_id, user=self.user)
            reccuring_expense.delete()
            return True
        except FinanceReccuringExpense.DoesNotExist:
            return False