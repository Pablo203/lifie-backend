from ..models import FinanceBudget, FinanceCategory
from django.contrib.auth.models import User
import logging

logger = logging.getLogger('lifie_backend')

class FinanceBudgetService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_budgets_for_user(self, order_fields: list[str] | None = None) -> list[FinanceBudget]:
        logger.info(f'Fetch budgets for user {self.user}')
        query = FinanceBudget.objects.filter(user=self.user)

        if order_fields is not None:
            return query.order_by(*order_fields)
        return query
    
    def create_budget_for_user(self, amount: float, category: FinanceCategory) -> FinanceBudget:
        logger.info(f'Create budget for user {self.user}')
        return FinanceBudget.objects.create(user=self.user, amount=amount, category=category)
    
    def get_budget_for_category(self, category: FinanceCategory) -> list[FinanceBudget]:
        logger.info(f'Fetch budgets for category for user {self.user}')
        return FinanceBudget.objects.filter(user=self.user, category=category)
    
    def get_budget_by_id(self, budget_id: str) -> list[FinanceBudget]:
        logger.info(f'Get budget by id for user {self.user}')
        return FinanceBudget.objects.filter(id=budget_id, user=self.user)
    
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