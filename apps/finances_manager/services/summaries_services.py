from ..models import FinanceAccount, FinanceCategory, FinanceExpense, FinanceIncome
from django.contrib.auth.models import User
from datetime import timedelta, datetime
from ...utils.services import PDFService
from django.db.models.manager import BaseManager
from django.http import HttpRequest
from ..translations import summary_pdf_translations
from typing import Any
from ...user_profile.services.user_profile_services import UserPreferencesService
from django.templatetags.static import static
from lifie_backend.settings import BACKEND_DOMAIN
from django.contrib.staticfiles.storage import staticfiles_storage
from ...subscriptions.services.subscriptions_services import UserSubscriptionsService

import logging

logger = logging.getLogger('lifie_backend')

class FinanceSummaryPDFService:
    def __init__(self, user: User, request: HttpRequest):
        self.user = user
        self.request = request

    def change_date_format(self, date_string: str) -> str:
        date = datetime.fromisoformat(date_string)
        return f'{date.day}-{date.month}-{date.year}'

    def generate_summary(self, summary_params: Any) -> bytes:
        filters = {}
        filters['date__range'] = (summary_params['date_from'], summary_params['date_to'])
        if summary_params['sort_by_account'] == 'true':
            try:
                account = FinanceAccount.objects.get(id=summary_params['account'])
                filters['account'] = account
            except FinanceAccount.DoesNotExist:
                pass
            
        if summary_params['sort_by_category'] == 'true':
            try:
                category = FinanceCategory.objects.get(id=summary_params['category'])
                filters['category'] = category
            except FinanceCategory.DoesNotExist:
                pass
        
        expenses = FinanceExpense.objects.filter(**filters)
        incomes = FinanceIncome.objects.filter(**filters)

        user_prefrences = UserPreferencesService(self.user).get_user_preferences()
        lang = user_prefrences.preferences['language']

        summary_pdf_translation = summary_pdf_translations.get(lang, summary_pdf_translations['pl'])

        now = datetime.now()

        image_path = 'images/logo.png'
        image_url = BACKEND_DOMAIN + static(image_path)

        context = {
            'show_expenses': summary_params['expenses'] == 'true',
            'show_incomes': summary_params['incomes'] == 'true',
            'expenses': expenses,
            'incomes': incomes,
            'translations': summary_pdf_translation,
            'summary_date': f'{now.day}-{now.month}-{now.year}',
            'date_from': self.change_date_format(summary_params['date_from']),
            'date_to': self.change_date_format(summary_params['date_to']),
            'img_path': image_url
        }
        return PDFService(self.request, 'finances_summary.html', context).generate_pdf()

class FinanceSummaryService:
    def __init__(self, user: User, date_from: str, date_to: str, lang: str) -> None:
        self.user = user
        self.date_from = date_from
        self.date_from_month = int(date_from[5:7])

        self.date_to = date_to
        self.date_to_month = int(date_to[5:7])
        self.lang = lang

        self.month_names_list_translations = {
            'en': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
            'pl': ['Sty', 'Lut', 'Mar', 'Kwi', 'Maj', 'Cze', 'Lip', 'Sie', 'Wrz', 'Paź', 'Lis', 'Gru']
        }

        self.month_names_list = self.month_names_list_translations[lang]

        self.time_unit = ''

    def get_expenses_from_accounts_for_user_by_dates_ranges(self):
        logger.info(f'Get expenses from accounts by dates ranges for user {self.user}')

        self._determine_time_unit()

        time_unit_values_list, time_unit_labels_list = self._get_time_units_values()

        user_accounts = FinanceAccount.objects.filter(user=self.user)
        user_expenses = FinanceExpense.objects.filter(user=self.user, date__range=[self.date_from, self.date_to])

        accounts_names, total_expenses, accounts_colors = self._count_expenses_incomes_by_accounts(user_accounts, user_expenses, time_unit_values_list)

        accounts_names, total_expenses, accounts_colors = self._filter_empty_categories_accounts(accounts_names, total_expenses, accounts_colors)

        if len(accounts_names):
            accounts_names, total_expenses, accounts_colors = self._sort_categories_accounts(accounts_names, total_expenses, accounts_colors)

        return {
                'account': accounts_names,
                'amount': total_expenses,
                'color': accounts_colors,
                'months': time_unit_labels_list,
            }
    
    def get_incomes_from_accounts_for_user_by_dates_ranges(self):
        logger.info(f'Get incomes from accounts by dates ranges for user {self.user}')

        self._determine_time_unit()

        time_unit_values_list, time_unit_labels_list = self._get_time_units_values()

        user_accounts = FinanceAccount.objects.filter(user=self.user)
        user_incomes = FinanceIncome.objects.filter(user=self.user, date__range=[self.date_from, self.date_to])

        accounts_names, total_incomes, accounts_colors = self._count_expenses_incomes_by_accounts(user_accounts, user_incomes, time_unit_values_list)

        accounts_names, total_incomes, accounts_colors = self._filter_empty_categories_accounts(accounts_names, total_incomes, accounts_colors)

        if len(accounts_names):
            accounts_names, total_incomes, accounts_colors = self._sort_categories_accounts(accounts_names, total_incomes, accounts_colors)

        return {
                'account': accounts_names,
                'amount': total_incomes,
                'color': accounts_colors,
                'months': time_unit_labels_list,
            }
    
    def get_expenses_from_categories_for_user_by_dates_ranges(self):
        logger.info(f'Get expenses from categories by dates ranges for user test {self.user}')

        self._determine_time_unit()

        time_unit_values_list, time_unit_labels_list = self._get_time_units_values()

        user_categories = FinanceCategory.objects.filter(user=self.user)
        user_expenses = FinanceExpense.objects.filter(user=self.user, date__range=[self.date_from, self.date_to])
        sorted_expenses = {}

        currencies_list = []

        for expense in user_expenses:
            currencySymbol = expense.account.currency.symbol if expense.account.currency is not None else '__COMPONENTS__.SUMMARIES.NO_CURRENCY'
            if (currencySymbol not in currencies_list):
                currencies_list.append(currencySymbol)

            if (currencySymbol not in sorted_expenses.keys()):
                sorted_expenses[currencySymbol] = [expense]
            else:
                sorted_expenses[currencySymbol].append(expense)

        currencies_categories = {}

        for currency in currencies_list:
            categories_names, total_expenses, categories_colors = self._count_expenses_incomes_by_categories_new(user_categories, sorted_expenses[currency], time_unit_values_list)

            categories_names, total_expenses, categories_colors = self._filter_empty_categories_accounts(categories_names, total_expenses, categories_colors)
            
            if len(categories_names):
                categories_names, total_expenses, categories_colors = self._sort_categories_accounts(categories_names, total_expenses, categories_colors)

            currencies_categories[currency] = {
                'category': categories_names,
                'amount': total_expenses,
                'color': categories_colors
            }

        categories_names, total_expenses, categories_colors = self._count_expenses_incomes_by_categories(user_categories, user_expenses, time_unit_values_list)

        categories_names, total_expenses, categories_colors = self._filter_empty_categories_accounts(categories_names, total_expenses, categories_colors)
        
        if len(categories_names):
            categories_names, total_expenses, categories_colors = self._sort_categories_accounts(categories_names, total_expenses, categories_colors)


        return {
            'currencies': currencies_list,
            'data': currencies_categories,
            'months': time_unit_labels_list
        }
    
    def get_incomes_from_categories_for_user_by_dates_ranges(self):
        logger.info(f'Get incomes from categories by dates ranges for user {self.user}')

        self._determine_time_unit()

        time_unit_values_list, time_unit_labels_list = self._get_time_units_values()

        user_categories = FinanceCategory.objects.filter(user=self.user)
        user_incomes = FinanceIncome.objects.filter(user=self.user, date__range=[self.date_from, self.date_to])

        sorted_incomes = {}

        currencies_list = []

        for income in user_incomes:
            currencySymbol = income.account.currency.symbol if income.account.currency is not None else '__COMPONENTS__.SUMMARIES.NO_CURRENCY'
            if (currencySymbol not in currencies_list):
                currencies_list.append(currencySymbol)

            if (currencySymbol not in sorted_incomes.keys()):
                sorted_incomes[currencySymbol] = [income]
            else:
                sorted_incomes[currencySymbol].append(income)

        currencies_categories = {}

        for currency in currencies_list:
            categories_names, total_incomes, categories_colors = self._count_expenses_incomes_by_categories_new(user_categories, sorted_incomes[currency], time_unit_values_list)

            categories_names, total_incomes, categories_colors = self._filter_empty_categories_accounts(categories_names, total_incomes, categories_colors)
            
            if len(categories_names):
                categories_names, total_incomes, categories_colors = self._sort_categories_accounts(categories_names, total_incomes, categories_colors)

            currencies_categories[currency] = {
                'category': categories_names,
                'amount': total_incomes,
                'color': categories_colors
            }

        categories_names, total_incomes, categories_colors = self._count_expenses_incomes_by_categories(user_categories, user_incomes, time_unit_values_list)

        categories_names, total_incomes, categories_colors = self._filter_empty_categories_accounts(categories_names, total_incomes, categories_colors)
        
        if len(categories_names):
            categories_names, total_incomes, categories_colors = self._sort_categories_accounts(categories_names, total_incomes, categories_colors)


        return {
            'currencies': currencies_list,
            'data': currencies_categories,
            'months': time_unit_labels_list
        }

    def _filter_empty_categories_accounts(
        self,
        categories_accounts: list[str],
        amounts: list[list[float]],
        colors: list[str]
    ) -> list[list[str], list[list[float]], list[str]]:
        filtered_categories_accounts = []
        filtered_amounts = []
        filtered_colors = []

        for i in range(0, len(categories_accounts)):
            total_amount = 0
            for j in range(0, len(amounts[i])):
                total_amount += amounts[i][j]

            if total_amount != 0:
                filtered_categories_accounts.append(categories_accounts[i])
                filtered_amounts.append(amounts[i])
                filtered_colors.append(colors[i])

        return [filtered_categories_accounts, filtered_amounts, filtered_colors]
    
    def _sort_categories_accounts(self, categories_accounts: list[str], values:list[list[float]], colors: list[str]):
        combined = sorted(
            zip(categories_accounts, values, colors),
            key=lambda x: sum(x[1]),
            reverse=True
        )

        categories_sorted, values_sorted, colors_sorted = zip(*combined)

        categories_sorted = list(categories_sorted)
        values_sorted = list(values_sorted)
        colors_sorted = list(colors_sorted)
        return [categories_sorted, values_sorted, colors_sorted]
    
    def _get_time_units_values(self):
        current_date = datetime.strptime(self.date_from, "%Y-%m-%d")
        time_units_labels_list = []
        time_unit_values_list = []

        datetime_date_from = datetime.strptime(self.date_from, "%Y-%m-%d")
        datetime_date_to = datetime.strptime(self.date_to, "%Y-%m-%d")

        if self.time_unit == "days":
            while current_date <= datetime_date_to:
                time_units_labels_list.append(current_date.strftime("%d %b %Y"))
                time_unit_values_list.append(current_date)
                current_date += timedelta(days=1)

        elif self.time_unit == "weeks":
            while current_date <= datetime_date_to:
                week_start = current_date
                week_end = min(datetime_date_to, current_date + timedelta(days=6))
                
                time_units_labels_list.append(f"Week {week_start.strftime('%d %b')} - {week_end.strftime('%d %b %Y')}")
                time_unit_values_list.append(week_start.isocalendar()[1])
                
                current_date += timedelta(weeks=1)

        elif self.time_unit == "months":
            current_year = datetime_date_from.year
            current_month = datetime_date_from.month

            while (current_year, current_month) <= (datetime_date_to.year, datetime_date_to.month):
                time_units_labels_list.append(f"{self.month_names_list[current_month - 1]} {current_year}")
                time_unit_values_list.append(current_month)

                current_month += 1
                if current_month > 12:
                    current_month = 1
                    current_year += 1

        elif self.time_unit == "years":
            current_year = datetime_date_from.year

            while current_year <= datetime_date_to.year:
                time_units_labels_list.append(str(current_year))
                time_unit_values_list.append(current_year)

                current_year += 1

        return [time_unit_values_list, time_units_labels_list]
    
    def _determine_time_unit(self):
        date_from = datetime.strptime(self.date_from, "%Y-%m-%d")
        date_to = datetime.strptime(self.date_to, "%Y-%m-%d")
        delta = (date_to - date_from).days
        
        if delta < 14:
            self.time_unit = 'days'
        elif delta < 84:
            self.time_unit = 'weeks'
        elif delta < 365:
            self.time_unit = 'months'
        else:
            self.time_unit = 'years'

    def _count_expenses_incomes_by_categories(
            self,
            user_categories: BaseManager[FinanceCategory],
            user_expenses_incomes: BaseManager[FinanceExpense],
            time_units_list: list[int]
        ):
        total_expenses_incomes_list = []
        categories_names = []
        categories_colors = []

        for user_category in user_categories.iterator():
            categories_names.append(user_category.name)
            categories_colors.append(user_category.color)
            category_total_expenses = []

            category_expenses_incomes = user_expenses_incomes.filter(category=user_category)
            for time_unit in time_units_list:
                time_unit_total_expenses = 0
                time_unit_expenses = 0
            
                if self.time_unit == 'days':
                    time_unit_expenses = category_expenses_incomes.filter(date=time_unit)
                elif self.time_unit == 'weeks':
                    time_unit_expenses = category_expenses_incomes.filter(date__week=time_unit)
                elif self.time_unit == 'months':
                    time_unit_expenses = category_expenses_incomes.filter(date__month=time_unit)
                elif self.time_unit == 'years':
                    time_unit_expenses = category_expenses_incomes.filter(date__year=time_unit)

                for time_unit_expense in time_unit_expenses.iterator():
                    time_unit_total_expenses += time_unit_expense.amount
                category_total_expenses.append(float(time_unit_total_expenses))

            total_expenses_incomes_list.append(category_total_expenses)
        
        return [categories_names, total_expenses_incomes_list, categories_colors]

    def _count_expenses_incomes_by_categories_new(
            self,
            user_categories: BaseManager[FinanceCategory],
            user_expenses_incomes: BaseManager[FinanceExpense],
            time_units_list: list[int]
        ):
        total_expenses_incomes_list = []
        categories_names = []
        categories_colors = []

        for user_category in user_categories.iterator():
            categories_names.append(user_category.name)
            categories_colors.append(user_category.color)
            category_total_expenses = []

            category_expenses_incomes = [item for item in user_expenses_incomes if item.category == user_category]
            for time_unit in time_units_list:
                time_unit_total_expenses = 0
                time_unit_expenses = 0
            
                if self.time_unit == 'days':
                    time_unit_expenses = self.filter_list_by_date(category_expenses_incomes, 'date', time_unit)
                elif self.time_unit == 'weeks':
                    time_unit_expenses = self.filter_list_by_date(category_expenses_incomes, 'date__week', time_unit)
                elif self.time_unit == 'months':
                    time_unit_expenses = self.filter_list_by_date(category_expenses_incomes, 'date__month', time_unit)
                elif self.time_unit == 'years':
                    time_unit_expenses = self.filter_list_by_date(category_expenses_incomes, 'date__year', time_unit)

                for time_unit_expense in time_unit_expenses:
                    time_unit_total_expenses += time_unit_expense.amount
                category_total_expenses.append(float(time_unit_total_expenses))

            total_expenses_incomes_list.append(category_total_expenses)
        
        return [categories_names, total_expenses_incomes_list, categories_colors]
    
    
    def filter_list_by_date(self, expenses, lookup, value):
        if lookup == 'date':
            return [e for e in expenses if e.date == value]
        elif lookup == 'date__week':
            return [e for e in expenses if e.date.isocalendar()[1] == value]
        elif lookup == 'date__month':
            return [e for e in expenses if e.date.month == value]
        elif lookup == 'date__year':
            return [e for e in expenses if e.date.year == value]
        else:
            return []

    def _count_expenses_incomes_by_accounts(
            self,
            user_accounts: BaseManager[FinanceAccount],
            user_expenses_incomes: BaseManager[FinanceExpense],
            time_units_list: list[int]
        ):
        total_expenses_incomes_list = []
        accounts_names = []
        accounts_colors = []

        for user_account in user_accounts.iterator():
            accounts_names.append(user_account.name)
            accounts_colors.append(user_account.color)
            category_total_expenses = []

            account_expenses_incomes = user_expenses_incomes.filter(account=user_account)
            for time_unit in time_units_list:
                time_unit_total_expenses = 0
                time_unit_expenses = 0
            
                if self.time_unit == 'days':
                    time_unit_expenses = account_expenses_incomes.filter(date=time_unit)
                elif self.time_unit == 'weeks':
                    time_unit_expenses = account_expenses_incomes.filter(date__week=time_unit)
                elif self.time_unit == 'months':
                    time_unit_expenses = account_expenses_incomes.filter(date__month=time_unit)
                elif self.time_unit == 'years':
                    time_unit_expenses = account_expenses_incomes.filter(date__year=time_unit)

                for time_unit_expense in time_unit_expenses.iterator():
                    time_unit_total_expenses += time_unit_expense.amount
                category_total_expenses.append(float(time_unit_total_expenses))

            total_expenses_incomes_list.append(category_total_expenses)
        
        return [accounts_names, total_expenses_incomes_list, accounts_colors]
