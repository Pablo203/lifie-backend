from celery import shared_task
from celery.schedules import crontab
from collections import defaultdict
from datetime import timedelta, datetime

import logging

from django.template.loader import render_to_string
from django.utils.timezone import now

from lifie_backend.celery import app
from lifie_backend.settings import EMAIL_HOST_USER

from ..authorization.services.user_service import GetUserService
from .services.budget_services import FinanceBudgetService, FinanceBudgetHistoryService
from .services.credit_services import FinanceCreditService
from .services.reccuring_expense_services import FinanceReccuringExpenseService
from .services.reccuring_incomes_services import FinanceReccuringIncomeService
from .translations import credits_translations
from ..utils.tasks import send_email_task
from ..user_profile.services.user_profile_services import UserPreferencesService
from ..subscriptions.services.subscriptions_services import UserSubscriptionsService
from django_celery_beat.models import PeriodicTask

logger = logging.getLogger('lifie_backend')

@shared_task
def send_credit_payment_reminder() -> None:
    current_day_of_month = now() + timedelta(weeks=1)
    credits = FinanceCreditService.get_credits_by_day(current_day_of_month.day)

    grouped_credits = defaultdict(list)
    for credit in credits:
        email = GetUserService().get_user_email(credit.user)
        grouped_credits[email].append(credit)

    for email, credits in grouped_credits.items():
        user = GetUserService().get_user_by_email(email)
        have_subscription = UserSubscriptionsService(user).get_user_subscriptions()[0]['finances']

        if not have_subscription:
            continue

        if len(credits) == 0:
            continue

        user_prefrences = UserPreferencesService(credits[0].user).get_user_preferences()
        lang = user_prefrences.preferences['language']
        template_name = f'email_credit_reminder_template_{lang}.html'
        credits_translation = credits_translations.get(lang, credits_translations['pl'])

        EMAIL_SUBJECT = credits_translation['credit_reminder_email_subject']
        FALLBACK_EMAIL_BODY = f'Hi, you have following credits upcoming {credits}'
        EMAIL_BODY = render_to_string(template_name, {
            'credits': credits
        })

        send_email_task.delay(
            EMAIL_SUBJECT,
            FALLBACK_EMAIL_BODY,
            EMAIL_HOST_USER,
            [email],
            html_message=EMAIL_BODY
        )

@shared_task
def reset_payments_for_credits_on_new_month() -> None:
    try:
        last_run = PeriodicTask.objects.only('last_run_at').get(task='reset-payments-for-credits-on-new-month').last_run_at
    except PeriodicTask.DoesNotExist:
        return
    if last_run is not None and last_run.month == datetime.now().month:
        return
    FinanceCreditService.set_paid_for_month_to_false()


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
    'reset-payments-for-credits-on-new-month': {
        'task': 'apps.finances_manager.tasks.reset_payments_for_credits_on_new_month',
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