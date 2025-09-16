from ..models import FinanceExpense, FinanceCategory, FinanceAccount
from datetime import datetime
from django.contrib.auth.models import User
from typing import Optional
import logging

logger = logging.getLogger('lifie_backend')

class FinanceExpenseService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_expenses_for_user_by_dates_ranges(
        self,
        date_from: datetime,
        date_to: datetime,
        excluded_accounts: Optional[list[FinanceAccount]] = None,
        order_fields: list[str] = ['-date'],
    ) -> list[FinanceExpense]:
        logger.info(f'Get expenses by dates ranges for user {self.user}')
        query = FinanceExpense.objects.filter(user=self.user, date__range=[date_from, date_to])
        if excluded_accounts:
            query = query.exclude(account__in=excluded_accounts)

        if order_fields is None:
            return query.order_by('-date')

        return query.order_by(*order_fields)


    def get_expenses_for_user_by_dates_ranges_and_category(
        self,
        date_from: datetime,
        date_to: datetime,
        category: FinanceCategory
    ) -> list[FinanceExpense]:
        logger.info(f'Get expenses by dates ranges and category for user {self.user}')
        return FinanceExpense.objects.filter(
            user=self.user,
            date__range=[date_from, date_to],
            category=category
        ).order_by('-date')

    def get_expenses_for_user_by_dates_ranges_and_account(
        self,
        date_from: datetime,
        date_to: datetime,
        account: FinanceAccount,
        order_fields: list[str] | None = None,
    ) -> list[FinanceExpense]:
        logger.info(f'Get expenses by dates ranges and account for user {self.user}')
        query = FinanceExpense.objects.filter(user=self.user, date__range=[date_from, date_to], account=account)
        
        if order_fields is not None:
            return query.order_by(*order_fields)
        return query
    
    def get_total_expenses_for_user_by_dates_and_category(
        self,
        date_from: datetime,
        date_to: datetime,
        category: FinanceCategory,
    ) -> float:
        logger.info(f'Get total expenses by dates ranges and category for user {self.user}')
        expenses = FinanceExpense.objects.filter(user=self.user, date__range=[date_from, date_to], category=category)

        total_expenses = 0

        for expense in expenses:
            total_expenses += expense.amount

        return total_expenses
    
    def get_percentage_expense_for_category_from_total_in_dates_ranges(
        self,
        date_from: datetime,
        date_to: datetime,
        category: FinanceCategory,
    ) -> float:
        logger.info(f'Get percentage income by dates ranges and category for user {self.user}')
        expenses_from_month = FinanceExpense.objects.filter(user=self.user, date__range=[date_from, date_to])

        total_expense_for_category = 0
        total_expense_for_rest = 0

        for expense in expenses_from_month:
            if expense.category == category:
                total_expense_for_category += expense.amount
            else:
                total_expense_for_rest += expense.amount

        if ((total_expense_for_category + total_expense_for_rest) == 0):
            return 0

        return total_expense_for_category / (total_expense_for_category + total_expense_for_rest) * 100
    
    def get_total_expenses_for_user_by_dates_and_account(
        self,
        date_from: datetime,
        date_to: datetime,
        account: FinanceAccount,
    ) -> float:
        logger.info(f'Get total expenses by dates ranges and account for user {self.user}')
        expenses = FinanceExpense.objects.filter(user=self.user, date__range=[date_from, date_to], account=account)

        total_expenses = 0

        for expense in expenses:
            total_expenses += expense.amount

        return total_expenses
    
    def get_percentage_expense_for_account_from_total_in_dates_ranges(
        self,
        date_from: datetime,
        date_to: datetime,
        account: FinanceAccount,
    ) -> float:
        logger.info(f'Get percentage income by dates ranges and account for user {self.user}')
        expenses_from_month = FinanceExpense.objects.filter(user=self.user, date__range=[date_from, date_to])

        total_expense_for_account = 0
        total_expense_for_rest = 0

        for expense in expenses_from_month:
            if expense.account == account:
                total_expense_for_account += expense.amount
            else:
                total_expense_for_rest += expense.amount

        if ((total_expense_for_account + total_expense_for_rest) == 0):
            return 0

        return total_expense_for_account / (total_expense_for_account + total_expense_for_rest) * 100

    
    def get_expenses_for_user_by_account(self, account: FinanceAccount) -> list[FinanceExpense]:
        logger.info(f'Get expenses by account for user {self.user}')
        return FinanceExpense.objects.filter(user=self.user, account=account)
    
    def get_expenses_for_user_by_category(self, category: FinanceCategory) -> list[FinanceExpense]:
        logger.info(f'Get expenses by category for user {self.user}')
        return FinanceExpense.objects.filter(user=self.user, category=category)
    
    def create_expense_for_user(
        self,
        description: str,
        category: FinanceCategory,
        amount: float,
        date: datetime,
        account: FinanceAccount,
        is_reccuring_expense: bool = False,
    ) -> FinanceExpense:
        logger.info(f'Create expense for user {self.user}')
        return FinanceExpense.objects.create(
            user=self.user,
            description=description,
            category=category,
            amount=amount,
            date=date,
            account=account,
            is_reccuring_expense=is_reccuring_expense,
        )

    def get_expense_list_by_id(self, expense_id: str) -> list[FinanceExpense]:
        logger.info(f'Get expense list by id for user {self.user}')
        return FinanceExpense.objects.filter(id=expense_id, user=self.user)
    
    def get_expense_by_id(self, expense_id: str) -> FinanceExpense:
        logger.info(f'Get expense by id for user {self.user}')
        return FinanceExpense.objects.get(id=expense_id, user=self.user)

    def update_expenses_category_by_category(self, old_category: FinanceCategory, new_category: FinanceCategory) -> list[FinanceExpense]:
        logger.info(f'Update expense for user {self.user}')
        return FinanceExpense.objects.filter(category=old_category, user=self.user).update(category=new_category)
    
    def update_expenses_category_by_ids(self, category: FinanceCategory, ids_list: list[str]) -> list[FinanceExpense]:
        logger.info(f'Update expenses category by ids for user {self.user}')
        return FinanceExpense.objects.filter(id__in=ids_list, user=self.user).update(category=category)
    
    def update_expenses_account_by_account(self, old_account: FinanceAccount, new_account: FinanceAccount) -> list[FinanceExpense]:
        logger.info(f'Update expenses account by account for user {self.user}')
        return FinanceExpense.objects.filter(account=old_account, user=self.user).update(account=new_account)

    def update_expenses_account_by_ids(self, account: FinanceAccount, ids_list: list[str]) -> list[FinanceExpense]:
        logger.info(f'Update expenses account by ids for user {self.user}')
        return FinanceExpense.objects.filter(id__in=ids_list, user=self.user).update(account=account)

    @staticmethod
    def update_expense_for_user(
        expense: FinanceExpense,
        description: str,
        amount: float,
        date: datetime,
        category: FinanceCategory,
        account: FinanceAccount
    ) -> FinanceExpense:
        logger.info(f'Update expense for user {expense.user}')
        expense.description = description
        expense.amount = amount
        expense.date = date
        expense.category = category
        expense.account = account
        expense.save()
        return expense
    
    def delete_expense_by_id(self, expense_id: str) -> bool:
        logger.info(f'Delete expense for user {self.user}')
        try:
            expense = FinanceExpense.objects.get(id=expense_id, user=self.user)
            expense.delete()
            return True
        except FinanceExpense.DoesNotExist:
            return False
