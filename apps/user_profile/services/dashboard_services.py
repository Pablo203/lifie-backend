from datetime import datetime, timedelta
import calendar
from itertools import groupby

from ...finances_manager.services.expense_service import FinanceExpenseService
from ...finances_manager.services.income_services import FinanceIncomeService
from typing import List

from django.contrib.auth.models import User
import logging

logger = logging.getLogger('lifie_backend')

class DashboardService:
    def __init__(self, user: User):
        self.user = user

        self.months_translations = {
            'en': {i: calendar.month_abbr[i] for i in range(1, 13)},
            'pl': {1: "Sty", 2: "Lut", 3: "Mar", 4: "Kwi", 5: "Maj", 6: "Cze",
                   7: "Lip", 8: "Sie", 9: "Wrz", 10: "Paź", 11: "Lis", 12: "Gru"},
        }

    def get_dashboard_chart_data(self, lang: str):
        logger.info(f'Fetching dashboard data for user {self.user.username}')
        current_date = datetime.now()
        end_date = current_date.replace(day=calendar.monthrange(current_date.year, current_date.month)[1])
        start_date = current_date.replace(year=current_date.year - 1, month=current_date.month, day=1)

        months_list = self.__get_months_list(current_date, lang)
        months_list.reverse()
        
        expenses = FinanceExpenseService(self.user).get_expenses_for_user_by_dates_ranges(start_date, end_date)
        incomes = FinanceIncomeService(self.user).get_incomes_for_user_by_dates_ranges(start_date, end_date)

        expenses_array = [0] * len(months_list)
        incomes_array = [0] * len(months_list)

        grouped_expenses = {}
        for (year, month, amount), group in groupby(expenses, key=lambda r: (r.date.year, r.date.month, r.amount)):
            key = f"{self.months_translations[lang][month]} {year}"
            grouped_expenses[key] = grouped_expenses.get(key, 0) + amount

        grouped_incomes = {}
        for (year, month, amount), group in groupby(incomes, key=lambda r: (r.date.year, r.date.month, r.amount)):
            key = f"{self.months_translations[lang][month]} {year}"
            grouped_incomes[key] = grouped_incomes.get(key, 0) + amount

        for i, month in enumerate(months_list):
            if month in grouped_expenses:
                expenses_array[i] = grouped_expenses[month]
            if month in grouped_incomes:
                incomes_array[i] = grouped_incomes[month]

        return [[expenses_array, incomes_array], months_list, lang]

    def __get_months_list(self, current_date: datetime, lang: str) -> List[str]:
        months_list = []
        for month_number in range(12):
            month = (current_date.month - month_number - 1) % 12 + 1
            year = current_date.year if month <= current_date.month else current_date.year - 1
            month_name = self.months_translations[lang].get(month, calendar.month_abbr[month])
            months_list.append(f"{month_name} {year}")

        return months_list