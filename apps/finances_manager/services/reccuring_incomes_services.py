from ..models import FinanceReccuringIncome, FinanceAccount, FinanceCategory
from .income_services import FinanceIncomeService
from django.contrib.auth.models import User
from datetime import datetime
from ...user_profile.services.notification_services import UserNotificationService
from ...subscriptions.services.subscriptions_services import UserSubscriptionsService
from django.utils.timezone import now
import logging

logger = logging.getLogger('lifie_backend')

class FinanceReccuringIncomeService:
    def __init__(self, user: User) -> None:
        self.user = user

    @staticmethod
    def create_reccuring_incomes_by_day() -> None:
        logger.info(f'Create incomes from reccuring incomes')
        current_day_of_month = now()

        reccuring_incomes = FinanceReccuringIncome.objects.filter(is_active=True, day_of_month_to_charge=current_day_of_month.day, add_everyday=False)

        for reccuring_income in reccuring_incomes:
            have_subscription = UserSubscriptionsService(reccuring_income.user).get_user_subscriptions()[0]['finances']
            if not have_subscription:
                continue
            FinanceIncomeService(reccuring_income.user).create_income_for_user(
                reccuring_income.name,
                reccuring_income.category,
                reccuring_income.amount,
                datetime.now(),
                reccuring_income.account
            )
            UserNotificationService(reccuring_income.user).create_notification('reccuring_income_created')

    @staticmethod
    def create_reccuring_incomes_everyday() -> None:
        logger.info(f'Create incomes from reccuring incomes')

        reccuring_incomes = FinanceReccuringIncome.objects.filter(is_active=True, add_everyday=True)

        for reccuring_income in reccuring_incomes:
            have_subscription = UserSubscriptionsService(reccuring_income.user).get_user_subscriptions()[0]['finances']
            if not have_subscription:
                continue
            FinanceIncomeService(reccuring_income.user).create_income_for_user(
                reccuring_income.name,
                reccuring_income.category,
                reccuring_income.amount,
                datetime.now(),
                reccuring_income.account
            )
            UserNotificationService(reccuring_income.user).create_notification('reccuring_income_created')


    def get_reccuring_incomes_for_user(self, order_fields: list[str]) -> list[FinanceReccuringIncome]:
        logger.info(f'Get reccuring incomes for user {self.user}')
        query = FinanceReccuringIncome.objects.filter(user=self.user)
        if order_fields is not None:
            return query.order_by(*order_fields)
        return query
    
    def filter_reccuring_incomes_by_id(self, reccuring_income_id: str) -> FinanceReccuringIncome:
        logger.info(f'Filter reccuring incomes by id for user {self.user}')
        return FinanceReccuringIncome.objects.filter(id=reccuring_income_id, user=self.user)
    
    def get_reccuring_income_by_id(self, reccuring_income_id: str) -> FinanceReccuringIncome:
        logger.info(f'Get reccuring income by id for user {self.user}')
        return FinanceReccuringIncome.objects.get(id=reccuring_income_id, user=self.user)

    def create_reccuring_income_for_user(
        self,
        amount: float,
        name: str,
        account: FinanceAccount,
        category: FinanceCategory,
        day_of_month: int,
        add_everyday: bool
    ) -> FinanceReccuringIncome:
        logger.info(f'Create reccuring income for user {self.user}')
        return FinanceReccuringIncome.objects.create(
            user=self.user,
            amount=amount,
            name=name,
            account=account,
            category=category,
            day_of_month_to_charge=day_of_month,
            add_everyday=add_everyday
        )
    
    @staticmethod
    def update_reccuring_incomes_for_user(
        reccuring_income: FinanceReccuringIncome,
        amount: float,
        name: str,
        account: FinanceAccount,
        category: FinanceCategory,
        day_of_month: int,
        is_active: bool,
        add_everyday: bool
    ) -> FinanceReccuringIncome:
        logger.info(f'Update reccuring income for user {reccuring_income.user}')
        if type(is_active) != bool:
            is_active = False if is_active == 'false' else True
        reccuring_income.amount = amount
        reccuring_income.name = name
        reccuring_income.account = account
        reccuring_income.category = category
        reccuring_income.day_of_month_to_charge = day_of_month
        reccuring_income.is_active = is_active
        reccuring_income.add_everyday = add_everyday
        reccuring_income.save()
        return reccuring_income

    def delete_reccuring_income_by_id(self, reccuring_income_id: str) -> bool:
        logger.info(f'Delete reccuring income by id for user {self.user}')
        try:
            reccuring_income = FinanceReccuringIncome.objects.get(id=reccuring_income_id, user=self.user)
            reccuring_income.delete()
            return True
        except FinanceReccuringIncome.DoesNotExist:
            return False