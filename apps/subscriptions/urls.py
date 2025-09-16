from django.urls import path
from .views.subscriptions_views import UserSubscriptionsView, get_non_expired_user_subscription_by_type, \
    get_trial_user_subscription_by_type, get_user_subscriptions, \
    cancel_all_user_subscriptions
from .views.checkout_views import CheckoutSessionView, StripeWebhookView, CancelSubscriptionView

urlpatterns = [
    path('', UserSubscriptionsView.as_view(), name='subscriptions_view'),
    path('user-subscriptions/', get_user_subscriptions, name='user_subscriptions'),
    path('checkout-session/', CheckoutSessionView.as_view(), name='checkout-session'),
    path('cancel-subscription/', CancelSubscriptionView.as_view(), name='cancel-subscription'),
    path('webhook/', StripeWebhookView.as_view(), name='stripe-webhook'),
    path('user-subscriptions/cancel-all/', cancel_all_user_subscriptions, name='cancel-all-user-subscriptions'),
    path('user-subscription/<str:subscription_type>/', get_non_expired_user_subscription_by_type, name='get_non_expired_user_subscription_by_type'),
    path('user-subscription/trial/<str:subscription_type>/', get_trial_user_subscription_by_type, name='get_trial_user_subscription_by_type')
]