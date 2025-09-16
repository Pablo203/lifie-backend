from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..services.car_fuel_type_services import CarFuelTypeService
from ..serializers.serializers_dropdowns import CarFuelTypeDropdownSerializer
from ...utils.services import ResponseService

from django.http import HttpRequest
import logging

logger = logging.getLogger('lifie_backend')

class CarFuelTypeView:
    @staticmethod
    @api_view(['GET'])
    def get_car_fuel_types(request: HttpRequest) -> Response:
        logger.info(f'User {request.user} accessed {request.path}')
        car_fuel_types = CarFuelTypeService().get_car_fuel_types()
        serializer_data = CarFuelTypeDropdownSerializer(car_fuel_types, many=True).data

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR_FUEL_TYPES', serializer_data)