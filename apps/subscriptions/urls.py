from django.urls import path
from .views.subscriptions_views import UserSubscriptionsView, SubscriptionsGet, \
    SubscriptionDurationsGet, get_non_expired_user_subscription_by_type, \
    get_trial_user_subscription_by_type, get_user_subscriptions, \
    cancel_all_user_subscriptions
from .views.checkout_views import CheckoutSessionView, StripeWebhookView, CancelSubscriptionView
from .views.stripe_views import stripe_mobile_cancel, stripe_mobile_success
from .views.referral_link_views import ReferralLinkViews, ReferralLinkUtil, ReferralLinkPost
from .views.premium_code_views import PremiumCodeViews, PremiumCodeUtil, PremiumCodePost

urlpatterns = [
    path('', UserSubscriptionsView.as_view(), name='subscriptions_view'),

    path('user-subscriptions/', get_user_subscriptions, name='user_subscriptions'),
    path('user-subscriptions/cancel-all/', cancel_all_user_subscriptions, name='cancel-all-user-subscriptions'),
    path('user-subscription/<str:subscription_type>/', get_non_expired_user_subscription_by_type, name='get_non_expired_user_subscription_by_type'),
    path('user-subscription/trial/<str:subscription_type>/', get_trial_user_subscription_by_type, name='get_trial_user_subscription_by_type'),

    path('checkout-session/', CheckoutSessionView.as_view(), name='checkout-session'),
    path('cancel-subscription/', CancelSubscriptionView.as_view(), name='cancel-subscription'),
    path('webhook/', StripeWebhookView.as_view(), name='stripe-webhook'),

    path('referral-link-check/<str:referral_link_name>/', ReferralLinkPost.check_referall_link, name='check_referral_link'),
    path('referral-link/<str:referral_link_id>/', ReferralLinkUtil.as_view(), name='get_referral_link'),
    path('referral-link/', ReferralLinkViews.as_view(), name='referral_link_view'),

    path('premium-code-use/', PremiumCodePost.use_premium_code),
    path('premium-code/<str:premium_code_id>/', PremiumCodeUtil.as_view(), name='get_referral_link'),
    path('premium-code/', PremiumCodeViews.as_view(), name='referral_link_view'),
    
    path('stripe/mobile-success/', stripe_mobile_success, name='stripe_mobile_success'),
    path('stripe/mobile-cancel/', stripe_mobile_cancel, name='stripe_mobile_cancel'),

    path('dropdowns/subscriptions-types/', SubscriptionsGet.get_subscriptions_types, name='get_subscriptions_types'),
    path('dropdowns/subscriptions-durations/', SubscriptionDurationsGet.get_subscription_durations, name='get_subscription_durations')
]