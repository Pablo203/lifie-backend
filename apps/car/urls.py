from django.urls import path

from .views.car_fuel_type_views import CarFuelTypeView
from .views.car_brand_views import CarBrandView
from .views import CarView, CarGet, CarInspectionView, CarInspectionGet, CarInsuranceView, \
    CarInsuranceGet, CarStationFuelTypeView, CarFuelingView, CarFuelingGet, CarMileageUnitView, \
    CarUserPreferencesView, CarMechanicInvoiceView, CarMechanicInvoiceGet, CarInvoicePositionView, \
    CarInvoicePositionGet, CarTicketGet, CarTicketView, CarTicketPost

urlpatterns = [
    path('user-preferences/', CarUserPreferencesView.as_view(), name='user_car_preferences_view'),

    path('info/by-id/<str:car_id>/', CarGet.get_car_from_user_by_id, name='get_car'),
    path('info/by-name/<str:car_name>/', CarGet.get_user_car_by_name, name='get_car_by_name'),
    path('info/', CarView.as_view(), name='car_info_view'),

    path('inspection/<str:car_inspection_id>/', CarInspectionGet.get_car_inspection_from_user_by_id, name='get_car_inspection'),
    path('inspection/', CarInspectionView.as_view(), name='car_inspection_view'),

    path('invoice/<str:car_mechanic_invoice_id>/', CarMechanicInvoiceGet.get_car_mechanic_invoice_from_user_by_id, name='get_car_invoice'),
    path('invoice/', CarMechanicInvoiceView.as_view(), name='car_invoice_view'),

    path('invoice-position/', CarInvoicePositionView.as_view(), name='car_invoice_position_view'),

    path('insurance/<str:car_insurance_id>/', CarInsuranceGet.get_car_insurance_from_user_by_id, name='get_car_insurance'),
    path('insurance/', CarInsuranceView.as_view(), name='car_insurance_view'),

    path('fueling/<str:car_fueling_id>/', CarFuelingGet.get_user_car_fueling_by_id, name='get_car_fueling'),
    path('fueling/', CarFuelingView.as_view(), name='car_fueling_view'),

    path('ticket/pay/<str:car_ticket_id>/', CarTicketPost.pay_car_ticket, name='pay_car_ticket'),
    path('ticket/<str:car_ticket_id>/', CarTicketGet.get_car_ticket_from_user_by_id, name='get_car_ticket'),
    path('ticket/', CarTicketView.as_view(), name='car_ticket_view'),

    path('details/insurance/<str:car_id>/', CarInsuranceGet.get_car_insurance_file, name='get_car_insurance_details'),
    path('details/car/<str:car_id>/', CarGet.get_user_car_details, name='car_details'),
    path('details/fueling/<str:car_id>/', CarFuelingGet.get_car_mechanic_positions_details, name='car_fueling_details'),
    path('details/invoice/get-file/<str:car_mechanic_invoice_id>/', CarMechanicInvoiceGet.get_car_mechanic_invoice_file, name='get_car_mechanic_invoice_file'),
    path('details/invoice/<str:car_mechanic_invoice_id>/', CarMechanicInvoiceGet.get_car_mechanic_invoice_details, name='car_invoice_position_details'),
    path('details/invoice-positions/<str:car_mechanic_invoice_id>/', CarInvoicePositionGet.get_car_mechanic_positions_details, name='car_invoice_position_details'),

    path('dropdowns/cars/', CarGet.get_user_cars, name='get_cars'),
    path('dropdowns/car-fuel-types/', CarFuelTypeView.get_car_fuel_types, name='get_car_fuel_types'),
    path('dropdowns/car-brands/', CarBrandView.get_car_brands, name='get_car_brands'),
    path('dropdowns/car-station-fuel-types/', CarStationFuelTypeView.get_car_station_fuel_types, name='get_car_station_fuel_types'),
    path('dropdowns/car-mileage-units/', CarMileageUnitView.get_car_mileage_units, name='get_car_mileage_units')
]