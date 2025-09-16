from ..models import ReferralLink, SubscriptionType, SubscriptionDuration, Subscription
from .subscriptions_services import UserSubscriptionsService, SubscriptionService
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from django.contrib.auth.models import User
from datetime import datetime

class ReferralLinkService:
    def __init__(self) -> None:
        pass

    def get_referral_links(self) -> list[ReferralLink]:
        return ReferralLink.objects.all()
    
    def filter_referral_link_by_id(self, id: str) -> list[ReferralLink]:
        return ReferralLink.objects.filter(id=id)
    
    def get_referral_link_by_id(self, id: str) -> ReferralLink:
        return ReferralLink.objects.get(id=id)
    
    def get_referral_link_by_name(self, name: str) -> ReferralLink:
        return ReferralLink.objects.get(name=name)
    
    def create_referral_link(
                             self,
                             name: str,
                             expiry_date: datetime,
                             subscription_type: SubscriptionType,
                             duration: SubscriptionDuration
                            ) -> ReferralLink:
        return ReferralLink.objects.create(
                                            name=name,
                                            expiry_date=expiry_date,
                                            subscription_type=subscription_type,
                                            duration=duration
                                        )
    
    def update_referral_link(
                            self,
                            referral_link: ReferralLink,
                            name: str,
                            expiry_date: datetime,
                            subscription_type: SubscriptionType,
                            duration: SubscriptionDuration
                        ) -> ReferralLink:
        referral_link.name = name
        referral_link.expiry_date = expiry_date
        referral_link.subscription_type = subscription_type
        referral_link.duration = duration
        referral_link.save()
        return referral_link
    
    def delete_referral_link(self, id: str) -> bool:
        try:
            referral_link = ReferralLink.objects.get(id=id)
            referral_link.delete()
            return True
        except ReferralLink.DoesNotExist:
            return False
        
    def update_referral_link_count(self, name: str) -> ReferralLink:
        referral_link = ReferralLink.objects.get(name=name)
        new_count = referral_link.registered_users + 1
        referral_link.registered_users = new_count
        referral_link.save()
        return referral_link
    
    def activate_referral_link_subscription(self, name: str, user: User):
        referral_link = ReferralLink.objects.get(name=name)
        subscription = Subscription.objects.get(subscription_type_id=referral_link.subscription_type)
        subscription_status = SubscriptionService().get_subscription_status_by_name('promo')
        subscription_duration = referral_link.duration.duration
        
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
                
        UserSubscriptionsService(user).create_user_subscription(
                subscription,
                duration,
                datetime.now(),
                subscription_status,
                ''
            )
    
    def enable_disable_referral_link_status(self, id: str) -> ReferralLink:
        referral_link = ReferralLink.objects.get(id=id)
        referral_link.enabled = not referral_link.enabled
        referral_link.save()
        return referral_link