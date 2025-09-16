from django.contrib import admin
from .models import Car, CarBrand, CarFuelType, CarInsurance, CarInspection, CarMechanicInvoice, \
MechanicInvoicePosition, CarMileageUnit, CarFueling, CarStationFuelType, CarUserPrefrences

# Register your models here.
admin.site.register(Car)
admin.site.register(CarBrand)
admin.site.register(CarFuelType)
admin.site.register(CarInsurance)
admin.site.register(CarInspection)
admin.site.register(CarMechanicInvoice)
admin.site.register(MechanicInvoicePosition)
admin.site.register(CarMileageUnit)
admin.site.register(CarFueling)
admin.site.register(CarStationFuelType)
admin.site.register(CarUserPrefrences)