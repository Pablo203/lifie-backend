from django.contrib.auth.models import User

from ...utils.services import CacheService
from ...utils.constants import CacheModules, CacheTypes

from ..models import CarUserPrefrences
from ...finances_manager.models import FinanceAccount, FinanceCategory
import logging

logger = logging.getLogger('lifie_backend')

class CarUserPreferencesService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_user_preferences(self) -> CarUserPrefrences:
        logger.info(f'Get user prefrences for user {self.user}')
        CACHE_SERVICE = CacheService(self.user, CacheModules.CAR, CacheTypes.PREFS)
        preferences = CACHE_SERVICE.get_data_from_cache()

        if preferences is None:
            prefs = CarUserPrefrences.objects.get(user=self.user)

            fueling_account = prefs.fueling_finances_account.id if prefs.fueling_finances_account is not None else None
            fueling_category = prefs.fueling_finances_category.id if prefs.fueling_finances_category is not None else None
            
            insurance_account = prefs.insurance_finances_account.id if prefs.insurance_finances_account is not None else None
            insurance_category = prefs.insurance_finances_category.id if prefs.insurance_finances_category is not None else None
            
            invoice_account = prefs.invoice_finances_account.id if prefs.invoice_finances_account is not None else None
            invoice_category = prefs.invoice_finances_category.id if prefs.invoice_finances_category is not None else None

            ticket_account = prefs.ticket_finances_account.id if prefs.ticket_finances_account is not None else None
            ticket_category = prefs.ticket_finances_category.id if prefs.ticket_finances_category is not None else None

            preferences = {
                'add_fueling_to_expenses': prefs.add_fueling_to_expenses,
                'fueling_expense_description': prefs.fueling_expense_description,
                'fueling_finances_account': fueling_account,
                'fueling_finances_category': fueling_category,
                
                'add_insurance_to_expenses': prefs.add_insurance_to_expenses,
                'insurance_expense_description': prefs.insurance_expense_description,
                'insurance_finances_account': insurance_account,
                'insurance_finances_category': insurance_category,
                
                'add_invoice_to_expenses': prefs.add_invoice_to_expenses,
                'invoice_expense_description': prefs.invoice_expense_description,
                'invoice_finances_account': invoice_account,
                'invoice_finances_category': invoice_category,
                
                'add_ticket_to_expenses': prefs.add_ticket_to_expenses,
                'ticket_expense_description': prefs.ticket_expense_description,
                'ticket_finances_account': ticket_account,
                'ticket_finances_category': ticket_category,
            }
            CACHE_SERVICE.set_data_to_cache(preferences, 3600)
        return preferences
    
    def create_user_preferences(
        self,
        account: FinanceAccount,
        category: FinanceCategory
    ) -> CarUserPrefrences:
        logger.info(f'Create user prefrences for user {self.user}')
        return CarUserPrefrences.objects.create(
            user=self.user,
            add_fueling_to_expenses=False,
            fueling_expense_description='',
            fueling_finances_account=account,
            fueling_finances_category=category,
            add_insurance_to_expenses=False,
            insurance_expense_description='',
            insurance_finances_account=account,
            insurance_finances_category=category,
            add_invoice_to_expenses=False,
            invoice_expense_description='',
            invoice_finances_account=account,
            invoice_finances_category=category,
            add_ticket_to_expenses=False,
            ticket_expense_description='',
            ticket_finances_account=account,
            ticket_finances_category=category
        )

    def update_user_car_preferences(
            self,
            add_fueling_to_expenses: bool,
            fueling_expense_description: str,
            fueling_account: FinanceAccount,
            fueling_category: FinanceCategory,
            add_insurance_to_expenses: bool,
            insurance_expense_description: str,
            insurance_account: FinanceAccount,
            insurance_category: FinanceCategory,
            add_invoice_to_expenses: bool,
            invoice_expense_description: str,
            invoice_account: FinanceAccount,
            invoice_category: FinanceCategory,
            add_ticket_to_expenses: bool,
            ticket_expense_description: str,
            ticket_account: FinanceAccount,
            ticket_category: FinanceCategory,
    ) -> CarUserPrefrences:
        logger.info(f'Update user prefrences for user {self.user}')
        user_prefrences = CarUserPrefrences.objects.get(user=self.user)
        
        user_prefrences.add_fueling_to_expenses=add_fueling_to_expenses
        user_prefrences.add_insurance_to_expenses=add_insurance_to_expenses
        user_prefrences.add_invoice_to_expenses=add_invoice_to_expenses
        user_prefrences.add_ticket_to_expenses=add_ticket_to_expenses

        user_prefrences.fueling_expense_description=fueling_expense_description
        user_prefrences.fueling_finances_account=fueling_account
        user_prefrences.fueling_finances_category=fueling_category

        user_prefrences.insurance_expense_description=insurance_expense_description
        user_prefrences.insurance_finances_account=insurance_account
        user_prefrences.insurance_finances_category=insurance_category

        user_prefrences.invoice_expense_description=invoice_expense_description
        user_prefrences.invoice_finances_account=invoice_account
        user_prefrences.invoice_finances_category=invoice_category

        user_prefrences.ticket_expense_description=ticket_expense_description
        user_prefrences.ticket_finances_account=ticket_account
        user_prefrences.ticket_finances_category=ticket_category
        user_prefrences.save()

        CacheService(self.user, CacheModules.CAR, CacheTypes.PREFS).clear_cache_data_by_key()