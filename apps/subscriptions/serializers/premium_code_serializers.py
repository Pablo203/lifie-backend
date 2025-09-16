from rest_framework import serializers
from ..models import PremiumCode

class PremiumCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PremiumCode
        fields = ['code', 'registered_users', 'enabled', 'expiry_date', 'subscription_type', 'duration']
