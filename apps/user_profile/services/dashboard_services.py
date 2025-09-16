from datetime import datetime
import calendar
from itertools import groupby

from ...finances_manager.services import FinanceAccountService, FinanceExpenseService, \
    FinanceIncomeService
from ...finances_manager.models import FinanceCredit, FinanceReccuringExpense, FinanceReccuringIncome

from typing import List
from ..translations import dashboard_translations

from django.contrib.auth.models import User
import logging
from decimal import Decimal

logger = logging.getLogger('lifie_backend')

class DashboardService:
    def __init__(self, user: User):
        self.user = user

        self.months_translations = {
            'en': {i: calendar.month_abbr[i] for i in range(1, 13)},
            'pl': {1: "Sty", 2: "Lut", 3: "Mar", 4: "Kwi", 5: "Maj", 6: "Cze",
                   7: "Lip", 8: "Sie", 9: "Wrz", 10: "Paź", 11: "Lis", 12: "Gru"},
        }

    def get_dashboard_calendar_events(self, lang: str, date_from: str, date_to: str, current_month: int):
        now = datetime.now()
        events = []

        try:
            user_credits = FinanceCredit.objects.filter(user=self.user)
            for credit in user_credits:
                color = '#4caf50'
                if credit.is_paid_for_month:
                    color = '#cc2323'
                events.append({
                    'title': credit.name,
                    'date': f'{now.year}-{str(current_month).zfill(2)}-{str(credit.day_of_month_to_charge).zfill(2)}',
                    'color': color
                })
        except FinanceCredit.DoesNotExist:
            pass

        try:
            user_reccuring_expenses = FinanceReccuringExpense.objects.filter(user=self.user)
            for reccuring_expense in user_reccuring_expenses:
                events.append({
                    'title': reccuring_expense.name,
                    'date': f'{now.year}-{str(current_month).zfill(2)}-{str(reccuring_expense.day_of_month_to_charge).zfill(2)}',
                    'color': '#cc2323'
                })
        except FinanceReccuringExpense.DoesNotExist:
            pass

        try:
            user_reccuring_incomes = FinanceReccuringIncome.objects.filter(user=self.user)
            for reccuring_income in user_reccuring_incomes:
                events.append({
                    'title': reccuring_income.name,
                    'date': f'{now.year}-{str(current_month).zfill(2)}-{str(reccuring_income.day_of_month_to_charge).zfill(2)}',
                    'color': '#cc2323'
                })
        except FinanceReccuringIncome.DoesNotExist:
            pass

        return events

    def get_dashboard_chart_data(self, lang: str):
        logger.info(f'Fetching dashboard data for user {self.user.username}')
        current_date = datetime.now()
        end_date = current_date.replace(day=calendar.monthrange(current_date.year, current_date.month)[1])
        start_date = current_date.replace(year=current_date.year - 1, month=current_date.month, day=1)

        months_list = self.__get_months_list(current_date, lang)
        months_list.reverse()
        
        dashboard_translation = dashboard_translations.get(lang, dashboard_translations['pl'])

        expense_translation = dashboard_translation['expenses']
        income_tranlsation = dashboard_translation['incomes']

        datasets_to_return = []

        user_accounts = FinanceAccountService(self.user).get_accounts_for_user()

        for account in user_accounts:
            expenses = FinanceExpenseService(self.user).get_expenses_for_user_by_dates_ranges_and_account(start_date, end_date, account)
            incomes = FinanceIncomeService(self.user).get_incomes_for_user_by_dates_ranges_and_account(start_date, end_date, account)

            expenses_array = [0] * len(months_list)
            grouped_expenses = {}
            for (year, month, amount), group in groupby(expenses, key=lambda r: (r.date.year, r.date.month, r.amount)):
                key = f"{self.months_translations[lang][month]} {year}"
                grouped_expenses[key] = grouped_expenses.get(key, 0) + amount

            
            incomes_array = [0] * len(months_list)
            grouped_incomes = {}
            for (year, month, amount), group in groupby(incomes, key=lambda r: (r.date.year, r.date.month, r.amount)):
                key = f"{self.months_translations[lang][month]} {year}"
                grouped_incomes[key] = grouped_incomes.get(key, 0) + amount


            for i, month in enumerate(months_list):
                if month in grouped_expenses:
                    expenses_array[i] = grouped_expenses[month]
                if month in grouped_incomes:
                    incomes_array[i] = grouped_incomes[month]

            currency = account.currency.name[-4:-1] if account.currency is not None else ''

            expenses_to_return = {
                'datasetData': expenses_array,
                'datasetLabel': f'{expense_translation} {currency}',
                'datasetColor': 'rgb(255, 0, 0)'
            }

            incomes_to_return = {
                'datasetData': incomes_array,
                'datasetLabel': f'{income_tranlsation} {currency}',
                'datasetColor': 'rgb(0, 255, 0)'
            }

            datasets_to_return.append(expenses_to_return)
            datasets_to_return.append(incomes_to_return)

        merged_data = {}

        for entry in datasets_to_return:
            label = entry['datasetLabel']
            data_list = entry['datasetData']
            
            if label not in merged_data:
                merged_data[label] = {
                    'datasetLabel': label,
                    'datasetColor': entry['datasetColor'],
                    'datasetData': [Decimal(0) if isinstance(x, Decimal) else 0 for x in data_list]
                }

            for i in range(len(data_list)):
                merged_data[label]['datasetData'][i] += data_list[i]

        result = [entry for entry in merged_data.values() if any(x != 0 for x in entry['datasetData'])]
        return [result, months_list, lang]

    def __get_months_list(self, current_date: datetime, lang: str) -> List[str]:
        months_list = []
        for month_number in range(12):
            month = (current_date.month - month_number - 1) % 12 + 1
            year = current_date.year if month <= current_date.month else current_date.year - 1
            month_name = self.months_translations[lang].get(month, calendar.month_abbr[month])
            months_list.append(f"{month_name} {year}")

        return months_list