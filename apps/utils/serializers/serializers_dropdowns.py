from rest_framework import serializers
from ..models import Vat

class VatDropdownSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vat
        fields = ['id', 'rate', 'name']