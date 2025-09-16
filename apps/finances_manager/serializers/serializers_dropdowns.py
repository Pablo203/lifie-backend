from rest_framework import serializers
from ..models import FinanceCategory, FinanceAccount, FinanceCurrency

class FinanceCategoryDropdownSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceCategory
        fields = ['id', 'name']

class FinanceAccountDropdownSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceAccount
        fields = ['id', 'name', 'exclude_from_total_balance']

class FinanceCurrencyDropdownSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceCurrency
        fields = ['id', 'name', 'symbol']