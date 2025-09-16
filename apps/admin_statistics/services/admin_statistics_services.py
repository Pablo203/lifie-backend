from django.contrib.auth.models import User
from ...subscriptions.models import UserSubscriptions

from ...subscriptions.services.subscriptions_services import SubscriptionService

import logging
from django.utils.timezone import now, timedelta
from datetime import date
from dateutil.relativedelta import relativedelta

logger = logging.getLogger('lifie_backend')

class AdminStatisticService:
    def __init__(self) -> None:
        pass

    def get_total_active_users(self) -> int:
        return User.objects.filter(is_active=True).count()
    
    def get_total_not_activated_users(self) -> int:
        return User.objects.filter(is_active=False).count()
    
    def get_logged_in_last_month_users(self) -> int:
        date_from = now() - timedelta(days=30)
        date_to = now()
        return User.objects.filter(last_login__range=[date_from, date_to]).count()
    
    def get_last_month_trial_subscription_by_type(self, type: str) -> int:
        subscription_id = SubscriptionService().get_subscription_by_type(type)
        today = date.today()
        first_day = today.replace(day=1) - relativedelta(months=1) 
        last_day = today.replace(day=1) - relativedelta(days=1)
        return UserSubscriptions.objects.filter(
            subscription_started__range=[first_day, last_day],
            is_trial=True,
            subscription_id=subscription_id
        ).count()
    
    def get_last_month_subscription_by_type(self, type: str) -> int:
        subscription_id = SubscriptionService().get_subscription_by_type(type)
        subscription_status = SubscriptionService().get_subscription_status_by_name('active')
        today = date.today()
        first_day = today.replace(day=1) - relativedelta(months=1)
        last_day = today.replace(day=1) - relativedelta(days=1)
        return UserSubscriptions.objects.filter(
            subscription_expires__range=[first_day, last_day],
            is_trial=False,
            subscription_id=subscription_id,
            subscription_status=subscription_status
        ).count()
    
    def get_current_trial_subscription_by_type(self, type: str) -> int:
        subscription_id = SubscriptionService().get_subscription_by_type(type)

        first_day = date.today().replace(day=1)
        last_day = date.today()
        return UserSubscriptions.objects.filter(
            subscription_started__range=[first_day, last_day],
            is_trial=True,
            subscription_id=subscription_id
        ).count()
    
    def get_current_subscription_by_type(self, type: str) -> int:
        subscription_id = SubscriptionService().get_subscription_by_type(type)
        subscription_status = SubscriptionService().get_subscription_status_by_name('active')
        first_day = date.today().replace(day=1)
        last_day = date.today()
        return UserSubscriptions.objects.filter(
            subscription_expires__range=[first_day, last_day],
            is_trial=False,
            subscription_id=subscription_id,
            subscription_status=subscription_status
        ).count()