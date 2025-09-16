from django.contrib import admin
from .models import UserSubscriptions, Subscription, SubscriptionStatus, SubscriptionType

# Register your models here.
admin.site.register(UserSubscriptions)
admin.site.register(Subscription)
admin.site.register(SubscriptionStatus)
admin.site.register(SubscriptionType)