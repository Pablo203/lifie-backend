from ..models import PremiumCode, UsedPremiumCode, Subscription, SubscriptionType, \
    SubscriptionDuration
from .subscriptions_services import UserSubscriptionsService, SubscriptionService
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from django.contrib.auth.models import User

class PremiumCodeService:
    def __init__(self) -> None:
        pass

    def get_premium_codes(self) -> list[PremiumCode]:
        return PremiumCode.objects.all()
    
    def filter_premium_code_by_id(self, id: str) -> list[PremiumCode]:
        return PremiumCode.objects.filter(id=id)
    
    def get_premium_code_by_id(self, id: str) -> PremiumCode:
        return PremiumCode.objects.get(id=id)
    
    def get_premium_code_by_code(self, code: str) -> PremiumCode:
        return PremiumCode.objects.get(code=code)
    
    def create_premium_code(
                            self,
                            code: str,
                            expiry_date: datetime,
                            subscription_type: SubscriptionType,
                            duration: SubscriptionDuration
                            ) -> PremiumCode:
        return PremiumCode.objects.create(
                                         code=code,
                                         expiry_date=expiry_date,
                                         subscription_type=subscription_type,
                                         duration=duration
                                        )
    
    def update_premium_code(
                            self,
                            premium_code: PremiumCode,
                            code: str,
                            expiry_date: datetime,
                            subscription_type: SubscriptionType,
                            duration: SubscriptionDuration
                            ):
        premium_code.code = code
        premium_code.expiry_date = expiry_date
        premium_code.subscription_type = subscription_type
        premium_code.duration = duration
        premium_code.save()
        return premium_code
    
    def delete_premium_code(self, id: str) -> bool:
        try:
            premium_code = PremiumCode.objects.get(id=id)
            premium_code.delete()
            return True
        except PremiumCode.DoesNotExist:
            return False
    
    def enable_disable_premium_code_status(self, id: str) -> PremiumCode:
        premium_code = PremiumCode.objects.get(id=id)
        premium_code.enabled = not premium_code.enabled
        premium_code.save()
        return premium_code
    
    def check_if_user_used_code(self, premium_code: PremiumCode, user: User) -> bool:
        try:
            UsedPremiumCode.objects.get(premium_code=premium_code, user=user)
            return True
        except UsedPremiumCode.DoesNotExist:
            return False
        
    def activate_premium_code(self, premium_code: PremiumCode, user: User) -> UsedPremiumCode:
        subscription = Subscription.objects.get(subscription_type_id=premium_code.subscription_type)
        subscription_status = SubscriptionService().get_subscription_status_by_name('promo')
        subscription_duration = premium_code.duration.duration

        duration = datetime.now()

        match subscription_duration:
            case '2_weeks':
                duration = duration + timedelta(weeks=2)
            case '4_weeks':
                duration = duration + timedelta(weeks=4)
            case '1_month':
                duration = duration + relativedelta(months=1)
            case '2_months':
                duration = duration + relativedelta(months=2)
            case '3_months':
                duration = duration + relativedelta(months=3)
            case '6_months':
                duration = duration + relativedelta(months=6)
            case '12_months':
                duration = duration + relativedelta(months=12)

        new_registered_users = premium_code.registered_users + 1
        premium_code.registered_users = new_registered_users
        premium_code.save()
                
        UserSubscriptionsService(user).create_user_subscription(
                subscription,
                duration,
                datetime.now(),
                subscription_status,
                ''
            )
        return UsedPremiumCode.objects.create(premium_code=premium_code, user=user)