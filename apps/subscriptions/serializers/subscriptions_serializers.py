from rest_framework import serializers
from ..models import SubscriptionType, SubscriptionDuration

class SubscriptionTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionType
        fields = ['id', 'name']

class SubscriptionDurationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionDuration
        fields = ['id', 'duration']