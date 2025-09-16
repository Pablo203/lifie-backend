from rest_framework import serializers
from ..models import Car, CarFuelType, CarBrand, CarStationFuelType, CarMileageUnit

class CarDropdownSerializer(serializers.ModelSerializer):
    class Meta:
        model = Car
        fields = ['id', 'name']

class CarFuelTypeDropdownSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarFuelType
        fields = ['id', 'name']

class CarBrandDropdownSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarBrand
        fields = ['id', 'name']

class CarStationFuelTypeDropdownSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarStationFuelType
        fields = ['id', 'name']

class CarMileageUnitDropdownSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarMileageUnit
        fields = ['id', 'name']