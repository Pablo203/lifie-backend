from ..models import FinanceIncome, FinanceAccount, FinanceCategory
from datetime import datetime
from django.contrib.auth.models import User
from typing import Optional
import logging

logger = logging.getLogger('lifie_backend')

class FinanceIncomeService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_incomes_for_user_by_dates_ranges(
        self,
        date_from: datetime,
        date_to: datetime,
        excluded_accounts: Optional[list[FinanceAccount]] = None,
        order_fields: list[str] = ['-date'],
    ) -> list[FinanceIncome]:
        logger.info(f'Get incomes by dates ranges for user {self.user}')
        query = FinanceIncome.objects.filter(user=self.user, date__range=[date_from, date_to])
        if excluded_accounts:
            query = query.exclude(account__in=excluded_accounts)

        if order_fields is None:
            return query.order_by('-date')

        return query.order_by(*order_fields)

    def get_incomes_for_user_by_dates_ranges_and_account(
        self,
        date_from: datetime,
        date_to: datetime,
        account: FinanceAccount,
        order_fields: list[str] | None = None,
    ) -> list[FinanceIncome]:
        logger.info(f'Get incomes by dates ranges and account for user {self.user}')
        query = FinanceIncome.objects.filter(user=self.user, date__range=[date_from, date_to], account=account)
        if order_fields is not None:
            return query.order_by(*order_fields)
        return query
    
    def get_incomes_for_user_by_dates_ranges_and_category(
        self,
        date_from: datetime,
        date_to: datetime,
        category: FinanceCategory,
        order_fields: list[str] | None = None,
    ) -> list[FinanceIncome]:
        logger.info(f'Get incomes by dates ranges and category for user {self.user}')
        query = FinanceIncome.objects.filter(user=self.user, date__range=[date_from, date_to], category=category)
        if order_fields is not None:
            return query.order_by(*order_fields)
        return query
    
    def get_total_incomes_for_user_by_dates_and_category(
        self,
        date_from: datetime,
        date_to: datetime,
        category: FinanceCategory,
    ) -> float:
        logger.info(f'Get total incomes by dates ranges and category for user {self.user}')
        incomes = FinanceIncome.objects.filter(user=self.user, date__range=[date_from, date_to], category=category)

        total_incomes = 0

        for income in incomes:
            total_incomes += income.amount

        return total_incomes
    
    def get_percentage_income_for_category_from_total_in_dates_ranges(
        self,
        date_from: datetime,
        date_to: datetime,
        category: FinanceCategory,
    ) -> float:
        logger.info(f'Get percentage income by dates ranges and category for user {self.user}')
        incomes_from_month = FinanceIncome.objects.filter(user=self.user, date__range=[date_from, date_to])

        total_income_for_category = 0
        total_income_for_rest = 0

        for income in incomes_from_month:
            if income.category == category:
                total_income_for_category += income.amount
            else:
                total_income_for_rest += income.amount

        if ((total_income_for_category + total_income_for_rest) == 0):
            return 0

        return total_income_for_category / (total_income_for_category + total_income_for_rest) * 100
    
    def get_total_incomes_for_user_by_dates_and_account(
        self,
        date_from: datetime,
        date_to: datetime,
        account: FinanceAccount,
    ) -> float:
        logger.info(f'Get total incomes by dates ranges and account for user {self.user}')
        incomes = FinanceIncome.objects.filter(user=self.user, date__range=[date_from, date_to], account=account)

        total_incomes = 0

        for income in incomes:
            total_incomes += income.amount

        return total_incomes
    
    def get_percentage_income_for_account_from_total_in_dates_ranges(
        self,
        date_from: datetime,
        date_to: datetime,
        account: FinanceAccount,
    ) -> float:
        logger.info(f'Get percentage income by dates ranges and account for user {self.user}')
        incomes_from_month = FinanceIncome.objects.filter(user=self.user, date__range=[date_from, date_to])

        total_income_for_account = 0
        total_income_for_rest = 0

        for income in incomes_from_month:
            if income.account == account:
                total_income_for_account += income.amount
            else:
                total_income_for_rest += income.amount

        if ((total_income_for_account + total_income_for_rest) == 0):
            return 0

        return total_income_for_account / (total_income_for_account + total_income_for_rest) * 100

    def get_incomes_for_user_by_category(self, category: FinanceCategory) -> list[FinanceIncome]:
        logger.info(f'Get incomes by category for user {self.user}')
        return FinanceIncome.objects.filter(user=self.user, category=category)
    
    def get_incomes_for_user_by_account(self, account: FinanceAccount) -> list[FinanceIncome]:
        logger.info(f'Get incomes by account for user {self.user}')
        return FinanceIncome.objects.filter(user=self.user, account=account)
    
    def create_income_for_user(
        self,
        description: str,
        category: FinanceCategory,
        amount: float,
        date: datetime,
        account: FinanceAccount
    ) -> FinanceIncome:
        logger.info(f'Create income for user {self.user}')
        return FinanceIncome.objects.create(user=self.user, description=description, category=category, amount=amount, date=date, account=account)

    def get_income_by_id(self, income_id: str) -> list[FinanceIncome]:
        logger.info(f'Get income by id for user {self.user}')
        return FinanceIncome.objects.filter(id=income_id, user=self.user)
    
    def update_incomes_category_by_category(self, old_category: FinanceCategory, new_category: FinanceCategory) -> list[FinanceIncome]:
        logger.info(f'Update incomes category by category for user {self.user}')
        return FinanceIncome.objects.filter(category=old_category, user=self.user).update(category=new_category)
    
    def update_incomes_category_by_ids(self, category: FinanceCategory, ids_list: list[str]) -> list[FinanceIncome]:
        logger.info(f'Update incomes category by ids for user {self.user}')
        return FinanceIncome.objects.filter(id__in=ids_list, user=self.user).update(category=category)

    def update_incomes_account_by_account(self, old_account: FinanceAccount, new_account: FinanceAccount) -> list[FinanceIncome]:
        logger.info(f'Update incomes account by account for user {self.user}')
        return FinanceIncome.objects.filter(account=old_account, user=self.user).update(account=new_account)
    
    def update_incomes_account_by_ids(self, account: FinanceAccount, ids_list: list[str]) -> list[FinanceIncome]:
        logger.info(f'Update incomes account by ids for user {self.user}')
        return FinanceIncome.objects.filter(id__in=ids_list, user=self.user).update(account=account)
    
    @staticmethod
    def update_income_for_user(
        income: FinanceIncome,
        description: str,
        amount: float,
        date: datetime,
        category: FinanceCategory,
        account: FinanceAccount
    ) -> FinanceIncome:
        logger.info(f'Update income for user {income.user}')
        income.description = description
        income.amount = amount
        income.date = date
        income.category = category
        income.account = account
        income.save()
        return income

    def delete_income_by_id(self, income_id: str) -> bool:
        logger.info(f'Delete income by id for user {self.user}')
        try:
            income = FinanceIncome.objects.get(id=income_id, user=self.user)
            income.delete()
            return True
        except FinanceIncome.DoesNotExist:
            return False