from django.contrib import admin
from .models import UserSubscriptions, Subscription, SubscriptionStatus, SubscriptionType,\
    ReferralLink, SubscriptionDuration, PremiumCode, UsedPremiumCode

# Register your models here.
admin.site.register(UserSubscriptions)
admin.site.register(Subscription)
admin.site.register(SubscriptionStatus)
admin.site.register(SubscriptionType)
admin.site.register(ReferralLink)
admin.site.register(SubscriptionDuration)
admin.site.register(PremiumCode)
admin.site.register(UsedPremiumCode)