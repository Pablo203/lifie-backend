from ..models import FinanceBudget, FinanceCategory, FinanceBudgetHistory
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger('lifie_backend')

class FinanceBudgetService:
    def __init__(self, user: User) -> None:
        self.user = user

    
    @staticmethod
    def get_all_budgets() -> list[FinanceBudget]:
        logger.info('Fetch all budgets')
        return FinanceBudget.objects.all()

    def get_budgets_for_user(self, order_fields: list[str] | None = None) -> list[FinanceBudget]:
        logger.info(f'Fetch budgets for user {self.user}')
        query = FinanceBudget.objects.filter(user=self.user)

        if order_fields is not None:
            return query.order_by(*order_fields)
        return query
    
    def create_budget_for_user(self, amount: float, category: FinanceCategory) -> FinanceBudget:
        logger.info(f'Create budget for user {self.user}')
        return FinanceBudget.objects.create(user=self.user, amount=amount, category=category)
    
    def filter_budget_for_category(self, category: FinanceCategory) -> list[FinanceBudget]:
        logger.info(f'Fetch budgets for category for user {self.user}')
        return FinanceBudget.objects.filter(user=self.user, category=category)
    
    def get_budget_for_category(self, category: FinanceCategory) -> FinanceBudget:
        logger.info(f'Fetch budgets for category for user {self.user}')
        return FinanceBudget.objects.get(user=self.user, category=category)
    
    def get_budget_by_id(self, budget_id: str) -> list[FinanceBudget]:
        logger.info(f'Get budget by id for user {self.user}')
        return FinanceBudget.objects.filter(id=budget_id, user=self.user)
    
    def check_if_expenses_over_budget(
            self,
            category: FinanceCategory,
            total_expenses_amount: float
        ) -> bool:
        try:
            budget = FinanceBudget.objects.get(user=self.user, category=category)

            return total_expenses_amount > budget.amount
        except FinanceBudget.DoesNotExist:
            return False
    
    @staticmethod
    def update_budget_for_user(
        budget: FinanceBudget,
        amount: float,
        category: FinanceCategory,
    ) -> FinanceBudget:
        logger.info(f'Update budget by id for user {budget.user}')
        budget.amount = amount
        budget.category = category
        budget.save()
        return budget
    
    def delete_budget_by_id(self, budget_id: str) -> bool:
        logger.info(f'Delete budget by id for user {self.user}')
        try:
            budget = FinanceBudget.objects.get(id=budget_id, user=self.user)
            budget.delete()
            return True
        except FinanceBudget.DoesNotExist:
            return False
        
class FinanceBudgetHistoryService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_budget_histories_for_user(self, budget: FinanceBudget, order_fields: list[str] | None = None) -> list[FinanceBudgetHistory]:
        query = FinanceBudgetHistory.objects.filter(user=self.user, budget=budget)
        if order_fields is not None:
            return query.order_by(*order_fields)

        return query

    def create_budget_history_for_user(self, amount: float, category: FinanceCategory, budget: FinanceBudget) -> FinanceBudgetHistory:
        logger.info(f'Create budget history for user {self.user}')
        now = timezone.now()
        first_day_of_current_month = now.replace(day=1)
        previous_month = first_day_of_current_month - timedelta(days=1)

        return FinanceBudgetHistory.objects.create(
            user=self.user,
            amount=amount,
            category=category,
            budget=budget,
            month=previous_month.month,
            year=previous_month.year
        )

    def check_if_budget_history_is_created(self, category: FinanceCategory, budget: FinanceBudget) -> bool:
        now = timezone.now()
        first_day_of_current_month = now.replace(day=1)
        previous_month = first_day_of_current_month - timedelta(days=1)

        try:
            FinanceBudgetHistory.objects.filter(
                user=self.user,
                budget=budget,
                category=category,
                month=previous_month.month, 
                year=previous_month.year
            )
            return True

        except FinanceBudgetHistory.DoesNotExist:
            return False