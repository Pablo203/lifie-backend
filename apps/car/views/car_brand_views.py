from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..services.car_brand_services import CarBrandService
from ..serializers.serializers_dropdowns import CarBrandDropdownSerializer
from ...utils.services import ResponseService

from django.http import HttpRequest
import logging

logger = logging.getLogger('lifie_backend')

class CarBrandView:
    @staticmethod
    @api_view(['GET'])
    def get_car_brands(request: HttpRequest) -> Response:
        logger.info(f'User {request.user} accessed {request.path}')
        car_brands = CarBrandService().get_car_brands()
        serializer_data = CarBrandDropdownSerializer(car_brands, many=True).data

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR_BRANDS', serializer_data)