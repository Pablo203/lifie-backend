from rest_framework import serializers
from ..models import FinanceCategory, FinanceIncome, \
    FinanceAccount, FinanceExpense, FinanceBudget, FinanceCredit, \
    FinanceReccuringExpense, FinanceAccountsTransfer, FinanceReccuringIncome

class FinanceCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceCategory
        fields = ['user', 'name']

class FinanceIncomeSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceIncome
        fields = ['user', 'category', 'date', 'amount', 'account', 'description']

class FinanceExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceExpense
        fields = ['user', 'category', 'date', 'amount', 'account', 'description']

class FinanceAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceAccount
        fields = ['name', 'exclude_from_total_balance', 'color', 'currency']

class FinanceBudgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceBudget
        fields = ['category', 'amount']

class FinanceCreditSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceCredit
        fields = ['amount', 'name', 'payments_left', 'account', 'category', 'day_of_month_to_charge']

class FinanceReccuringExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceReccuringExpense
        fields = ['amount', 'name', 'account', 'category', 'day_of_month_to_charge', 'is_active']

class FinanceAccountsTransferSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceAccountsTransfer
        fields = ['from_account', 'to_account', 'date_of_transfer', 'amount_from', 'amount_to']

class FinanceReccuringIncomeSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceReccuringIncome
        fields = ['amount', 'name', 'account', 'category', 'day_of_month_to_charge', 'is_active', 'add_everyday']