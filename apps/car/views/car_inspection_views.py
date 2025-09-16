import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import CarInspection, Car
from ..services import CarInspectionService, CarService

from ..serializers.serializers import CarInspectionSerializer

from ...utils.services import get_user_by_id, ResponseService
import logging

logger = logging.getLogger('lifie_backend')

class CarInspectionGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_car_inspection_from_user_by_id(request: HttpRequest, car_inspection_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            car_inspection = CarInspectionService(user).filter_car_inspection_for_user_by_id(car_inspection_id)
        except CarInspection.DoesNotExist as ex:
            logger.error(f"Error in get_car_inspection_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CAR_INSPECTION')
        
        serializer_data = CarInspectionSerializer(car_inspection, many=True).data

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR_INSPECTION', serializer_data)

@method_decorator(csrf_exempt, name='dispatch')
class CarInspectionView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        user = get_user_by_id(request.user.id)

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        cars_inspections = CarInspectionService(user).get_car_inspections_for_user(order_fields)

        cars_inspections_list = [
            {
                'id': car_inspection.id,
                'car': car_inspection.car.name,
                'date_of_inspection': car_inspection.date_of_inspection,
                'expiry_date': car_inspection.expiry_date,
            } for car_inspection in cars_inspections
        ]

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.CARS_INSPECTIONS',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    cars_inspections_list
                                                )
    
    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            car_id = data.get('car')
            date_of_inspection = data.get('date_of_inspection')
            expiry_date = data.get('expiry_date')

            if not user_id or not car_id or not date_of_inspection or not expiry_date:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_CAR_DATE_OF_INSPECTION_EXPIRY_DATE'})
            
            try:
                user = get_user_by_id(user_id)
                car = CarService(user).get_car_for_user_by_id(car_id)
            except Car.DoesNotExist as ex:
                logger.error(f"Error in CarView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_INSPECTION'}, status=400)
            
            car_inspection = CarInspectionService(user).create_car_inspection_for_user(car, date_of_inspection, expiry_date)

            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.CAR_INSPECTION', 'car_inspection_id': car_inspection.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarInspectionView post: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            car_inspection_id = data.get('id')

            car_id = data.get('car')
            date_of_inspection = data.get('date_of_inspection')
            expiry_date = data.get('expiry_date')

            if not car_id or not date_of_inspection or not expiry_date:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CAR_DATE_OF_INSPECTION_EXPIRY_DATE'})
            
            try:
                user = get_user_by_id(request.user.id)
                car_inspection = CarInspectionService(user).get_car_inspection_for_user_by_id(car_inspection_id)
                car = CarService(user).get_car_for_user_by_id(car_id)
            except Car.DoesNotExist as ex:
                logger.error(f"Error in CarInspectionView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR'}, status=400)
            except CarInspection.DoesNotExist as ex:
                logger.error(f"Error in CarInspectionView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_INSPECTION'}, status=400)
            
            car_inspection = CarInspectionService.update_car_inspection(car_inspection, car, date_of_inspection, expiry_date)
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.CAR_INSPECTION', 'car_inspection_id': car_inspection.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarInspectionView put: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
    
    def delete(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            car_inspection_id = request.GET.get('car_inspection_id')

            if not car_inspection_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CAR_INSPECTION_ID'}, status=400)
        
            user = get_user_by_id(request.user.id)
            success = CarInspectionService(user).delete_car_inspection_by_id(car_inspection_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_INSPECTION'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.CAR_INSPECTION'}, status=200)
        except Exception as ex:
            logger.error(f"Error in CarInspectionView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)