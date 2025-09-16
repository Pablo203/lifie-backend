import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import Car, CarFueling
from ..services import CarService, CarFuelingService

from ..serializers.serializers import CarFuelingSerializer

from ...utils.services import get_user_by_id, ResponseService
import logging

logger = logging.getLogger('lifie_backend')

class CarFuelingGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_user_car_fueling_by_id(request: HttpRequest, car_fueling_id: str) -> Response:
        logger.info(f'User {request.user} accessed {request.path}')
        try:
            user = get_user_by_id(request.user.id)
            car_fuelings = CarFuelingService(user).filter_car_fueling_for_user_by_id(car_fueling_id)
        except CarFueling.DoesNotExist as ex:
            logger.error(f"Error in get_user_car_fueling_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CAR_FUELING')

        serializer_data = CarFuelingSerializer(car_fuelings, many=True).data

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR_FUELING', serializer_data)
    
    @staticmethod
    @api_view(['GET'])
    def get_car_mechanic_positions_details(request: HttpRequest, car_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")

        try:
            user = get_user_by_id(request.user.id)
            car = CarService(user).get_car_for_user_by_id(car_id)
            fuelings = CarFuelingService(user).filter_car_fuelings_for_details(car)
        except CarFueling.DoesNotExist as ex:
            logger.error(f"Warning in CarFueling post: {str(ex)}")
            pass
        
        car_fuelings_list = [
            {
                'id': fueling.id,
                'price_per_liter': fueling.price_per_liter,
                'liters': fueling.liters,
                'total_price': fueling.total_price,
                'distance_travelled': fueling.distance_travelled,
                'date_of_fueling': fueling.date_of_fueling,
                'time_of_fueling': fueling.time_of_fueling,
            } for fueling in fuelings
        ]

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR_FUELINGS', car_fuelings_list)
    
@method_decorator(csrf_exempt, name='dispatch')
class CarFuelingView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        user = get_user_by_id(request.user.id)

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        car_fuelings = CarFuelingService(user).get_car_fuelings_for_user(order_fields)

        car_fuelings_list = [
            {
                'id': car_fueling.id,
                'car': car_fueling.car.name,
                'price_per_liter': car_fueling.price_per_liter,
                'liters': car_fueling.liters,
                'total_price': car_fueling.total_price,
                'distance_travelled': car_fueling.distance_travelled,
                'date_of_fueling': car_fueling.date_of_fueling,
                'time_of_fueling': car_fueling.time_of_fueling
            } for car_fueling in car_fuelings
        ]
        
        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.CAR_FUELINGS',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    car_fuelings_list
                                                )
    
    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            car_id = data.get('car')
            price_per_liter = data.get('price_per_liter')
            liters = data.get('liters')
            total_price = data.get('total_price')
            distance_travelled = data.get('distance_travelled')
            new_mileage = data.get('new_mileage')
            date_of_fueling = data.get('date_of_fueling')
            time_of_fueling = data.get('time_of_fueling')

            if not distance_travelled and not new_mileage:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.DISTANCE_TRAVELLED_AND_NEW_MILEAGE_ARE_EMPTY'})

            if not user_id or not car_id or not price_per_liter or not liters or not total_price or not date_of_fueling or not time_of_fueling:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_CAR_ID_PRICE_PER_LITER_LITERS_TOTAL_PRICE_DISTANCE_TRAVELLED_DATE_OF_FUELING_TIME_OF_FUELING'})
            
            try:
                user = get_user_by_id(user_id)
                car = CarService(user).get_car_for_user_by_id(car_id)
            except Car.DoesNotExist as ex:
                logger.error(f"Error in CarFuelingView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR'}, status=400)
            
            car_fueling = CarFuelingService(user).create_car_fueling_for_user(
                car,
                price_per_liter,
                liters,
                total_price,
                distance_travelled,
                car.mileage,
                new_mileage,
                date_of_fueling,
                time_of_fueling
            )

            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.CAR_FUELING', 'car_fueling_id': car_fueling.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarFuelingView post: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            car_fueling_id = data.get('id')

            car_id = data.get('car')
            price_per_liter = data.get('price_per_liter')
            liters = data.get('liters')
            total_price = data.get('total_price')
            distance_travelled = data.get('distance_travelled')
            new_mileage = data.get('new_mileage')
            date_of_fueling = data.get('date_of_fueling')
            time_of_fueling = data.get('time_of_fueling')

            if not distance_travelled and not new_mileage:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.DISTANCE_TRAVELLED_AND_NEW_MILEAGE_ARE_EMPTY'})

            if not car_id or not price_per_liter or not liters or not total_price or not distance_travelled or not date_of_fueling or not time_of_fueling:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CAR_ID_PRICE_PER_LITER_LITERS_TOTAL_PRICE_DISTANCE_TRAVELLED_DATE_OF_FUELING_TIME_OF_FUELING'})
            
            try:
                user = get_user_by_id(request.user.id)
                car_fueling = CarFuelingService(user).get_car_fueling_for_user_by_id(car_fueling_id)
                car = CarService(user).get_car_for_user_by_id(car_id)
            except CarFueling.DoesNotExist as ex:
                logger.error(f"Error in CarFuelingView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_FUELING'}, status=400)
            except Car.DoesNotExist as ex:
                logger.error(f"Error in CarFuelingView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR'}, status=400)
            
            car_fueling = CarFuelingService.update_car_fueling(car_fueling, car, price_per_liter, liters, total_price, distance_travelled, date_of_fueling, time_of_fueling)
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.CAR_FUELING', 'car_fueling_id': car_fueling.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarFuelingView put: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)

    def delete(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            car_fueling_id = request.GET.get('car_fueling_id')

            if not car_fueling_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CAR_FUELING_ID'}, status=400)
        
            user = get_user_by_id(request.user.id)
            success = CarFuelingService(user).delete_car_fueling_by_id(car_fueling_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_FUELING'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.CAR_FUELING'}, status=200)
        except Exception as ex:
            logger.error(f"Error in CarFuelingView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)