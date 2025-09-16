from rest_framework import serializers
from ..models import Car, CarInspection, CarInsurance, CarFueling, CarMechanicInvoice, \
    MechanicInvoicePosition, CarTicket

class CarSerializer(serializers.ModelSerializer):
    class Meta:
        model = Car
        fields = [
            'brand',
            'model',
            'year',
            'name',
            'registration',
            'vin',
            'fuel_type',
            'mileage',
            'mileage_unit'
        ]

class CarInspectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarInspection
        fields = ['car', 'date_of_inspection', 'expiry_date']

class CarTicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarTicket
        fields = ['car', 'price', 'date_of_ticket', 'date_of_payment', 'date_to_pay', 'is_paid']

class CarMechanicInvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarMechanicInvoice
        fields = [
            'car',
            'date_of_invoice',
            'city_of_invoice',
            'seller_name',
            'seller_address',
            'seller_nip',
            'invoice_number',
            'total_price'
        ]

class CarInvoicePositionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MechanicInvoicePosition
        fields = [
            'invoice',
            'amount',
            'price',
            'vat',
            'description',
            'mechanic_symb',
            'lp'
        ]

class CarInsuranceSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarInsurance
        fields = [
            'car',
            'insurer',
            'date_from',
            'date_to',
            'oc',
            'ac',
            'nnw',
            'assistance',
            'amount',
            'insurance_number',
            'phone_number'
        ]

class CarFuelingSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarFueling
        fields = [
            'car',
            'price_per_liter',
            'liters',
            'total_price',
            'distance_travelled',
            'date_of_fueling',
            'time_of_fueling'
        ]