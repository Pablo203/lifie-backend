from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..services import CarMileageUnitService
from ..serializers.serializers_dropdowns import CarMileageUnitDropdownSerializer
from ...utils.services import ResponseService

from django.http import HttpRequest
import logging

logger = logging.getLogger('lifie_backend') 

class CarMileageUnitView:
    @staticmethod
    @api_view(['GET'])
    def get_car_mileage_units(request: HttpRequest) -> Response:
        logger.info(f'User {request.user} accessed {request.path}')
        car_mileage_units = CarMileageUnitService().get_car_mileage_units()
        serializer_data = CarMileageUnitDropdownSerializer(car_mileage_units, many=True).data
        
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR_MILEAGE_UNITS', serializer_data)