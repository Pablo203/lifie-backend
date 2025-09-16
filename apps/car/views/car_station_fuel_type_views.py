from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..services.car_station_fuel_type_services import CarStationFuelTypeService
from ..serializers.serializers_dropdowns import CarStationFuelTypeDropdownSerializer
from ...utils.services import ResponseService

from django.http import HttpRequest
import logging

logger = logging.getLogger('lifie_backend')

class CarStationFuelTypeView:
    @staticmethod
    @api_view(['GET'])
    def get_car_station_fuel_types(request: HttpRequest) -> Response:
        logger.info(f'User {request.user} accessed {request.path}')
        car_station_fuel_types = CarStationFuelTypeService().get_car_station_fuel_types()
        serializer_data = CarStationFuelTypeDropdownSerializer(car_station_fuel_types, many=True).data

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR_STATION_FUEL_TYPES', serializer_data)