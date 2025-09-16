from ..models import FinanceCredit, FinanceAccount, FinanceCategory, FinanceCreditPayment
from .expense_service import FinanceExpenseService
from django.contrib.auth.models import User
from datetime import datetime
from ...user_profile.services.notification_services import UserNotificationService
from collections import defaultdict
from django.template.loader import render_to_string
from lifie_backend.settings import EMAIL_HOST_USER
from ...authorization.services.user_service import GetUserService
from ..translations import credits_translations
from ...utils.tasks import send_email_task
from ...user_profile.services.user_profile_services import UserPreferencesService
from ...subscriptions.services.subscriptions_services import UserSubscriptionsService

import logging

logger = logging.getLogger('lifie_backend')

class FinanceCreditService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_credits_for_user(self, order_fields: list[str]) -> list[FinanceCredit]:
        logger.info(f'Get credits for user {self.user}')
        query = FinanceCredit.objects.filter(user=self.user)
        if order_fields is not None:
            return query.order_by(*order_fields)

        return query
    
    def filter_credits_for_user_by_id(self, credits_ids: list[str]) -> list[FinanceCredit]:
        logger.info(f'Filter credits for user {self.user} by id')
        return FinanceCredit.objects.filter(user=self.user, id__in=credits_ids)
    
    def create_credit_for_user(
        self,
        amount: float,
        name: str,
        payments_left: int,
        account: FinanceAccount,
        category: FinanceCategory,
        day_of_month: int
    ) -> FinanceCredit:
        logger.info(f'Create credit for user {self.user}')
        return FinanceCredit.objects.create(
            user=self.user,
            amount=amount,
            name=name,
            payments_left=payments_left,
            account=account,
            category=category,
            day_of_month_to_charge=day_of_month
        )
    
    def filter_credit_by_id(self, credit_id: str) -> list[FinanceCredit]:
        logger.info(f'Filter credits by id for user {self.user}')
        return FinanceCredit.objects.filter(id=credit_id, user=self.user)
    
    def get_credit_by_id(self, credit_id: str) -> FinanceCredit:
        logger.info(f'Get credit by id for user {self.user}')
        return FinanceCredit.objects.get(id=credit_id, user=self.user)
    
    def mark_credits_as_paid(self, credits_ids: list[str]) -> list[FinanceCredit]:
        logger.info(f'Mark credits as paid for user {self.user}')
        finance_credits = FinanceCredit.objects.filter(id__in=credits_ids, user=self.user)

        updated_credits = []

        for credit in finance_credits:
            if credit.is_paid_for_month:
                continue
            expense = FinanceExpenseService(credit.user).create_expense_for_user(
                credit.name,
                credit.category,
                credit.amount,
                datetime.now(),
                credit.account,
            )
            FinanceCreditPayment.objects.create(
                user=self.user,
                credit=credit,
                expense=expense,
                date_of_payment=datetime.now()
            )
            credit.is_paid_for_month=True
            credit.payments_left = credit.payments_left - 1
            credit.save()
            updated_credits.append(credit)

        return updated_credits
    
    def get_credit_payments(self, credit: FinanceCredit) -> list[FinanceCreditPayment]:
        return FinanceCreditPayment.objects.filter(user=self.user, credit=credit)
    
    def delete_paid_credits(self, credits_ids: list[str]) -> None:
        logger.info(f'Delete paid credits for user {self.user}')
        notification_send = False
        finance_credits = FinanceCredit.objects.filter(id__in=credits_ids, user=self.user)
        for credit in finance_credits:
            if credit.payments_left == 0:
                credit.delete()
                if not notification_send:
                    notification_send = True
                    UserNotificationService(self.user).create_notification('credit_paid_off')
    
    @staticmethod
    def update_credit_for_user(
        credit: FinanceCredit,
        amount: float,
        name: str,
        payments_left: int,
        account: FinanceAccount,
        category: FinanceCategory,
        day_of_month: int
    ):
        logger.info(f'Update credit for user {credit.user}')
        credit.amount = amount
        credit.name = name
        credit.payments_left = payments_left
        credit.account = account
        credit.category = category
        credit.day_of_month_to_charge = day_of_month
        credit.save()
        return credit
    
    def delete_credit_by_id(self, credit_id: str) -> bool:
        logger.info(f'Delete credit for user {self.user}')
        try:
            credit = FinanceCredit.objects.get(id=credit_id, user=self.user)
            credit.delete()
            return True
        except FinanceCredit.DoesNotExist:
            return False
        
    @staticmethod
    def get_credits_by_day(day_of_month: int) -> list[FinanceCredit]:
        logger.info('Get credits by day')
        return FinanceCredit.objects.filter(day_of_month_to_charge=day_of_month, is_paid_for_month=False).order_by('user')
    
    @staticmethod
    def get_credits_from_first_week() -> list[FinanceCredit]:
        logger.info('Get credits from first week')
        return FinanceCredit.objects.filter(day_of_month_to_charge__in=[1, 2, 3, 4, 5, 6, 7], is_paid_for_month=False).order_by('user')
    
    @staticmethod
    def set_paid_for_month_to_false() -> list[FinanceCredit]:
        logger.info('Set paid to false for month')
        return FinanceCredit.objects.update(is_paid_for_month=False)
    
class FinanceCreditPaymentService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_credit_payments_for_user(self, credit: FinanceCredit) -> list[FinanceCreditPayment]:
        logger.info(f'Get credit payments for user {self.user}')
        return FinanceCreditPayment.objects.filter(user=self.user, credit=credit).order_by('date_of_payment')
    
    @staticmethod
    def send_reminder_about_credits_payments(credits: list[FinanceCredit]) -> None:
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