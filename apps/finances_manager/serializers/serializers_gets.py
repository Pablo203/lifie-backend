from rest_framework import serializers
from ..models import FinanceCategory

class FinanceCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceCategory
        fields = ['id', 'name', 'color']
