from django.contrib.auth.models import User
from ..models import UserSubscriptions, Subscription, SubscriptionStatus, SubscriptionType, \
SubscriptionDuration
from datetime import datetime
import stripe
import logging

from ...utils.services import CacheService
from ...utils.constants import CacheModules, CacheTypes

logger = logging.getLogger('lifie_backend')

class UserSubscriptionsService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_user_subscriptions(self):
        logger.info(f'Fetch user subscriptions for user {self.user.username}')
        CACHE_SERVICE = CacheService(self.user, CacheModules.SUBSCRIPTIONS, CacheTypes.SUBSCRIPTIONS)
        subscription_info = CACHE_SERVICE.get_data_from_cache()

        if subscription_info is None:
            user_subscriptions = UserSubscriptions.objects.filter(
                user=self.user,
                subscription_expires__gt=datetime.now()
            )
            subscriptions = Subscription.objects.all()
            subscription_info = {}

            for subscription in subscriptions:
                is_user_subscription = bool(user_subscriptions.filter(subscription_id=subscription))
                subscription_info[subscription.subscription_type_id.name] = is_user_subscription
            
            CACHE_SERVICE.set_data_to_cache(subscription_info, 3600)

        return [subscription_info]
    
    def get_user_active_subscription(self, subscription: Subscription) -> UserSubscriptions:
        subscription_status = SubscriptionService().get_subscription_status_by_name('active')
        return UserSubscriptions.objects.get(
            user=self.user,
            subscription_id=subscription,
            subscription_status=subscription_status,
            subscription_expires__gt=datetime.now()
        )

    def get_user_subscriptions_for_table(self) -> UserSubscriptions:
        logger.info(f'Fetch user subscriptions for table for user {self.user.username}')
        user_subscriptions = UserSubscriptions.objects.filter(
            user=self.user,
            subscription_expires__gt=datetime.now()
        )
        subscription_info = []

        for user_subscription in user_subscriptions:
            subscription = user_subscription.subscription_id

            subscription_info.append({
                'type': subscription.subscription_type_id.name,
                'subscription_id': user_subscription.stripe_subscription_id,
                'expires': user_subscription.subscription_expires,
                'status': user_subscription.subscription_status.name
            })
        return subscription_info
    
    def get_non_expired_user_subscription_by_type(
            self,
            subscription_type: SubscriptionType
        ) -> list[UserSubscriptions]:
        logger.info(f'Fetch non expired subscriptions for user {self.user.username}')
        subscription = Subscription.objects.get(subscription_type_id=subscription_type)
        return UserSubscriptions.objects.filter(
            user=self.user,
            subscription_id=subscription,
            subscription_expires__gt=datetime.now()
        )
    
    def get_trial_user_subscription_by_type(
            self,
            subscription_type: SubscriptionType
        ) -> list[UserSubscriptions]:
        logger.info(f'Fetch trial user subscriptions for user {self.user.username}')
        subscription = Subscription.objects.get(subscription_type_id=subscription_type)
        return UserSubscriptions.objects.filter(
            user=self.user,
            subscription_id=subscription,
            is_trial=True
        )

    def create_user_subscription(
        self,
        subscription_id: Subscription,
        subscription_expires: datetime,
        subscription_started: datetime,
        subscription_status: SubscriptionStatus,
        stripe_subscription_id: str
    ) -> UserSubscriptions:
        logger.info(f'Create subscription for user {self.user.username}')
        CacheService(self.user, CacheModules.SUBSCRIPTIONS, CacheTypes.SUBSCRIPTIONS).clear_cache_data_by_key()
        return UserSubscriptions.objects.create(
            user=self.user,
            subscription_id=subscription_id,
            subscription_expires=subscription_expires,
            subscription_started=subscription_started,
            subscription_status=subscription_status,
            stripe_subscription_id=stripe_subscription_id
        )
    
    def create_trial_user_subscription(
        self,
        subscription_id: Subscription,
        subscription_expires: datetime,
        subscription_started: datetime,
        subscription_status: SubscriptionStatus,
    ) -> UserSubscriptions:
        logger.info(f'Create trial subscription for user {self.user.username}')
        CacheService(self.user, CacheModules.SUBSCRIPTIONS, CacheTypes.SUBSCRIPTIONS).clear_cache_data_by_key()
        return UserSubscriptions.objects.create(
            user=self.user,
            subscription_id=subscription_id,
            subscription_expires=subscription_expires,
            subscription_started=subscription_started,
            subscription_status=subscription_status,
            is_trial=True
        )
    
    def update_subscription_expiration(self, user_subscription: UserSubscriptions, expiration: datetime, stripe_subscription_id: str) -> UserSubscriptions:
        CacheService(self.user, CacheModules.SUBSCRIPTIONS, CacheTypes.SUBSCRIPTIONS).clear_cache_data_by_key()
        user_subscription.subscription_expires = expiration
        user_subscription.stripe_subscription_id = stripe_subscription_id
        user_subscription.save()
        return user_subscription

    @staticmethod
    def cancel_user_subscription(stripe_subscription_id: str) -> Subscription:
        logger.info(f'Cancel user subscription')
        user_subscription = UserSubscriptions.objects.get(stripe_subscription_id=stripe_subscription_id)
        user_subscription.subscription_status = SubscriptionStatus.objects.get(name='cancelled')
        user_subscription.save()
        try:
            stripe.Subscription.delete(stripe_subscription_id)
            CacheService(user_subscription.user, CacheModules.SUBSCRIPTIONS, CacheTypes.SUBSCRIPTIONS).clear_cache_data_by_key()
        except stripe.error.StripeError as e:
            logger.error(str(e))

    def cancel_all_user_subscriptions(self) -> None:
        logger.info(f'Cancel all user subscriptions for user {self.user.username}')
        user_subscriptions = UserSubscriptions.objects.filter(user=self.user)
        try:
            for subscription in user_subscriptions:
                if subscription.stripe_subscription_id:
                    stripe.Subscription.delete(subscription.stripe_subscription_id)
        except stripe.error.StripeError as e:
            logger.error(str(e))
        except Exception as ex:
            logger.error(str(ex))
    
class SubscriptionService:
    def __init__(self) -> None:
        pass

    def get_subscription_by_type(self, subscription_type_name: str) -> Subscription:
        subscription_type = SubscriptionType.objects.get(name=subscription_type_name)
        return Subscription.objects.get(subscription_type_id=subscription_type)
    
    def get_subscription_by_stripe_price_id(self, stripe_price_id: str) -> Subscription:
        return Subscription.objects.get(stripe_module_price_id=stripe_price_id)
    
    def get_subscription_status_by_name(self, name: str) -> SubscriptionStatus:
        return SubscriptionStatus.objects.get(name=name)
    
    def get_subscription_type_by_name(self, name: str) -> SubscriptionType:
        return SubscriptionType.objects.get(name=name)
    
    def get_subscription_type_by_id(self, id: str) -> SubscriptionType:
        return SubscriptionType.objects.get(id=id)
    
    def get_subscriptions_types(self) -> list[SubscriptionType]:
        return SubscriptionType.objects.all().order_by('name')
    
class SubscriptionDurationService:
    def __init__(self) -> None:
        pass

    def get_subscription_duration_by_id(self, id: str) -> SubscriptionDuration:
        return SubscriptionDuration.objects.get(id=id)

    def get_subscription_durations(self) -> list[SubscriptionDuration]:
        return SubscriptionDuration.objects.all().order_by('duration')