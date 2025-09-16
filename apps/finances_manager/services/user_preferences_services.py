from django.contrib.auth.models import User

from ..models import FinanceUserPreferences
from ...finances_manager.models import FinanceAccount, FinanceCategory
import logging

logger = logging.getLogger('lifie_backend')

class FinanceUserPreferencesService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_user_preferences(self) -> FinanceUserPreferences:
        logger.info(f'Get user prefrences for user {self.user}')
        return FinanceUserPreferences.objects.get(user=self.user)
    
    def create_user_preferences(
        self,
        account: FinanceAccount,
        category: FinanceCategory
    ) -> FinanceUserPreferences:
        logger.info(f'Create user prefrences for user {self.user}')
        return FinanceUserPreferences.objects.create(
            user=self.user,
            default_finance_category=category,
            default_finance_account=account
        )
    
    def update_user_finance_preferences(
        self,
        category: FinanceCategory,
        account: FinanceAccount
    ) -> FinanceUserPreferences:
        logger.info(f'Update user prefrences for user {self.user}')
        user_prefrences = FinanceUserPreferences.objects.get(user=self.user)
        user_prefrences.default_finance_account = account
        user_prefrences.default_finance_category = category
        user_prefrences.save()
