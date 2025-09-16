from rest_framework import serializers
from ..models import ReferralLink

class ReferralLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReferralLink
        fields = ['name', 'registered_users', 'enabled', 'expiry_date', 'subscription_type', 'duration']