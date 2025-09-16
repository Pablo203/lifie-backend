from rest_framework import serializers
from ..models import UserSubscriptions

class UserSubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSubscriptions
        fields = ['user', 'subscription_id', 'subscription_expires',
                  'subscription_started', 'subscription_status',
                  'stripe_subscription_id', 'is_trial']