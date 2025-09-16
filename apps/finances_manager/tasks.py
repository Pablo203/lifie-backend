from celery import shared_task, chain
from celery.schedules import crontab
from datetime import timedelta, datetime

import logging

from django.utils.timezone import now

from lifie_backend.celery import app

from .services.budget_services import FinanceBudgetService, FinanceBudgetHistoryService
from .services.credit_services import FinanceCreditService
from .services.reccuring_expense_services import FinanceReccuringExpenseService
from .services.reccuring_incomes_services import FinanceReccuringIncomeService
from .services.credit_services import FinanceCreditPaymentService
from django_celery_beat.models import PeriodicTask

logger = logging.getLogger('lifie_backend')

@shared_task
def send_credit_payment_reminder() -> None:
    current_day_of_month = now() + timedelta(weeks=1)
    credits = FinanceCreditService.get_credits_by_day(current_day_of_month.day)
    FinanceCreditPaymentService.send_reminder_about_credits_payments(credits)

@shared_task
def send_credit_payment_reminder_start_of_month(_=None) -> None:
    logger.info('Task: send_credit_payment_reminder_start_of_month')
    credits = FinanceCreditService.get_credits_from_first_week()
    FinanceCreditPaymentService.send_reminder_about_credits_payments(credits)

@shared_task
def reset_payments_for_credits_on_new_month() -> None:
    logger.info('Task: reset_payments_for_credits_on_new_month')
    FinanceCreditService.set_paid_for_month_to_false()

@shared_task
def run_monthly_credit_tasks():
    chain(
        reset_payments_for_credits_on_new_month.s(),
        send_credit_payment_reminder_start_of_month.s()
    )()


@shared_task
def create_reccuring_expenses() -> None:
    FinanceReccuringExpenseService.create_reccuring_expenses()

@shared_task
def create_reccuring_incomes_by_day() -> None:
    FinanceReccuringIncomeService.create_reccuring_incomes_by_day()

@shared_task
def create_reccuring_incomes_everyday() -> None:
    FinanceReccuringIncomeService.create_reccuring_incomes_everyday()

@shared_task
def create_budget_histories() -> None:
    budgets = FinanceBudgetService.get_all_budgets()

    for budget in budgets:
        finance_budget_history_service = FinanceBudgetHistoryService(budget.user)
        is_created = finance_budget_history_service.check_if_budget_history_is_created(
            category=budget.category,
            budget=budget
        )

        if is_created:
            continue

        finance_budget_history_service.create_budget_history_for_user(
            amount=budget.amount,
            category=budget.category,
            budget=budget
        )




app.conf.beat_schedule = {
    'send-credit-payment-remainder': {
        'task': 'apps.finances_manager.tasks.send_credit_payment_reminder',
        'schedule': crontab(minute=0, hour=0)
    },
    'run-monthly-credit-tasks': {
        'task': 'apps.finances_manager.tasks.run_monthly_credit_tasks',
        'schedule': crontab(minute=0, hour=0, day_of_month='1')
    },
    'create-reccuring-expenses': {
        'task': 'apps.finances_manager.tasks.create_reccuring_expenses',
        'schedule': crontab(minute=0, hour=0)
    },
    'create-reccuring-incomes-by-day': {
        'task': 'apps.finances_manager.tasks.create_reccuring_incomes_by_day',
        'schedule': crontab(minute=0, hour=0)
    },
    'create-reccuring-incomes-everyday': {
        'task': 'apps.finances_manager.tasks.create_reccuring_incomes_everyday',
        'schedule': crontab(minute=0, hour=0)
    },
    'create-budget-histories': {
        'task': 'apps.finances_manager.tasks.create_budget_histories',
        'schedule': crontab(minute='*/1')
    }
}