from rest_framework import serializers
from ..models import FinanceCategory, FinanceAccount

class FinanceCategoryDropdownSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceCategory
        fields = ['id', 'name']

class FinanceAccountDropdownSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceAccount
        fields = ['id', 'name', 'exclude_from_total_balance']
