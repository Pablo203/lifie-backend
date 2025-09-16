from django.contrib.auth.models import User

from ...utils.services import CacheService
from ...utils.constants import CacheModules, CacheTypes

from ..models import FinanceUserPreferences, FinanceAccount, FinanceCategory
import logging

logger = logging.getLogger('lifie_backend')

class FinanceUserPreferencesService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_user_preferences(self) -> FinanceUserPreferences:
        logger.info(f'Get user prefrences for user {self.user}')
        CACHE_SERVICE = CacheService(self.user, CacheModules.FINANCES, CacheTypes.PREFS)
        preferences = CACHE_SERVICE.get_data_from_cache()

        if preferences is None:
            prefs = FinanceUserPreferences.objects.get(user=self.user)
            preferences = {
                'finance_category': prefs.default_finance_category.id if prefs.default_finance_category is not None else None,
                'finance_account': prefs.default_finance_account.id if prefs.default_finance_account is not None else None
             }
            CACHE_SERVICE.set_data_to_cache(preferences, 3600)
        return preferences
    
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
        
        CacheService(self.user, CacheModules.FINANCES, CacheTypes.PREFS).clear_cache_data_by_key()
