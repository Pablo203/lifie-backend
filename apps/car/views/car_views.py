import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import Car, CarBrand, CarFuelType, CarMileageUnit, CarInspection, CarInsurance
from ..services import CarService, CarBrandService, CarFuelTypeService, CarMileageUnitService, \
    CarInspectionService, CarInsuranceService

from ..serializers.serializers import CarSerializer
from ..serializers.serializers_dropdowns import CarDropdownSerializer

from ...utils.services import get_user_by_id, ResponseService
import logging

logger = logging.getLogger('lifie_backend')

class CarGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_user_car_details(request: HttpRequest, car_id: str) -> Response:
        user = get_user_by_id(request.user.id)
        car = CarService(user).get_car_for_user_by_id(car_id)

        data_to_return = {
            'name': car.name,
            'brand': car.brand.name,
            'model': car.model,
            'year': car.year,
            'registration': car.registration,
            'vin': car.vin,
            'fuel_type': car.fuel_type.name,
            'mileage': car.mileage,
            'power': car.power,
            'engine_size': car.engine_size,
            'mileage_unit': car.mileage_unit.name
        }

        try:
            inspection = CarInspectionService(user).get_current_car_inspection(car)
            data_to_return['inspection_date'] = inspection.date_of_inspection
            data_to_return['inspection_expiration_date'] = inspection.expiry_date
        except CarInspection.DoesNotExist as ex:
            data_to_return['inspection_date'] = ''
            data_to_return['inspection_expiration_date'] = ''

        try:
            insurance = CarInsuranceService(user).get_current_car_insurance(car)
            data_to_return['insurance_insurer'] = insurance.insurer
            data_to_return['insurance_date_from'] = insurance.date_from
            data_to_return['insurance_date_to'] = insurance.date_to
            data_to_return['insurance_oc'] = insurance.oc
            data_to_return['insurance_ac'] = insurance.ac
            data_to_return['insurance_nnw'] = insurance.nnw
            data_to_return['insurance_assistance'] = insurance.assistance
            data_to_return['insurance_amount'] = insurance.amount
        except CarInspection.DoesNotExist as ex:
            data_to_return['insurance_insurer'] = ''
            data_to_return['insurance_date_from'] = ''
            data_to_return['insurance_date_to'] = ''
            data_to_return['insurance_oc'] = False
            data_to_return['insurance_ac'] = False
            data_to_return['insurance_nnw'] = False
            data_to_return['insurance_assistance'] = False
            data_to_return['insurance_amount'] = ''

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CARS', [data_to_return])

    @staticmethod
    @api_view(['GET'])
    def get_user_cars(request: HttpRequest) -> Response:
        logger.info(f'User {request.user} accessed {request.path}')
        user_id = request.user.id
        user = get_user_by_id(user_id)
        cars = CarService(user).get_cars_for_user(['name'])

        serializer_data = CarDropdownSerializer(cars, many=True).data
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CARS', serializer_data)

    @staticmethod
    @api_view(['GET'])
    def get_car_from_user_by_id(request: HttpRequest, car_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            car = CarService(user).filter_car_for_user_by_id(car_id)
        except Car.DoesNotExist as ex:
            logger.error(f"Error in get_car_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CAR')
        
        serializer_data = CarSerializer(car, many=True).data

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR', serializer_data)
    
    @staticmethod
    @api_view(['GET'])
    def get_user_car_by_name(request: HttpRequest, car_name: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        data_to_return = []
        try:
            user = get_user_by_id(request.user.id)
            car = CarService(user).get_car_by_name(car_name)
            data_to_return = [{'id': car.id, 'name': car.name}]
        except Car.DoesNotExist as ex:
            logger.error(f"Error in get_user_car_by_name: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CAR', data_to_return)

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR', data_to_return)

@method_decorator(csrf_exempt, name='dispatch')
class CarView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        user = get_user_by_id(request.user.id)

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        cars = CarService(user).get_cars_for_user(order_fields)

        cars_list = [
            {
                'id': car.id,
                'brand': car.brand.name,
                'model': car.model,
                'year': car.year,
                'name': car.name,
                'registration': car.registration,
                'vin': car.vin,
                'fuel_type': car.fuel_type.name,
                'mileage': car.mileage,
                'mileage_unit': car.mileage_unit.name
            } for car in cars
        ]

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.CARS',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    cars_list
                                                )
    
    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            brand_id = data.get('brand')
            model = data.get('model')
            year = data.get('year')
            name = data.get('name')
            fuel_type_id = data.get('fuel_type')
            mileage = data.get('mileage')
            vin = data.get('vin')
            registration = data.get('registration')
            mileage_unit_id = data.get('mileage_unit')

            if not user_id or not brand_id or not model or not year or not name or not fuel_type_id or not mileage or not vin or not registration or not mileage_unit_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_BRAND_MODEL_YEAR_NAME_FUEL_TYPE_MILEAGE_VIN_REGISTRATION'})
            
            try:
                user = get_user_by_id(user_id)
                car_brand = CarBrandService().get_car_brand_by_id(brand_id)
                car_fuel_type = CarFuelTypeService().get_car_fuel_type_by_id(fuel_type_id)
                car_mileage_unit = CarMileageUnitService().get_car_mileage_unit_by_id(mileage_unit_id)
            except CarBrand.DoesNotExist as ex:
                logger.error(f"Error in CarView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_BRAND'}, status=400)
            except CarFuelType.DoesNotExist as ex:
                logger.error(f"Error in CarView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_FUEL_TYPE'}, status=400)
            except CarMileageUnit.DoesNotExist as ex:
                logger.error(f"Error in CarView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_MILEAGE_UNIT'}, status=400)
            
            car = CarService(user).create_car_for_user(car_brand, model, year, name, vin, registration, car_fuel_type, mileage, car_mileage_unit)

            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.CAR', 'car_id': car.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarView post: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            car_id = data.get('id')

            brand_id = data.get('brand')
            model = data.get('model')
            year = data.get('year')
            name = data.get('name')
            fuel_type_id = data.get('fuel_type')
            mileage = data.get('mileage')
            vin = data.get('vin')
            registration = data.get('registration')
            mileage_unit_id = data.get('mileage_unit')

            if not brand_id or not model or not year or not name or not fuel_type_id or not mileage or not vin or not registration or not mileage_unit_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.BRAND_MODEL_YEAR_NAME_FUEL_TYPE_MILEAGE_VIN_REGISTRATION'})
            
            try:
                user = get_user_by_id(request.user.id)
                car = CarService(user).get_car_for_user_by_id(car_id)
                car_brand = CarBrandService().get_car_brand_by_id(brand_id)
                car_fuel_type = CarFuelTypeService().get_car_fuel_type_by_id(fuel_type_id)
                car_mileage_unit = CarMileageUnitService().get_car_mileage_unit_by_id(mileage_unit_id)
            except Car.DoesNotExist as ex:
                logger.error(f"Error in CarView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR'}, status=400)
            except CarBrand.DoesNotExist as ex:
                logger.error(f"Error in CarView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_BRAND'}, status=400)
            except CarFuelType.DoesNotExist as ex:
                logger.error(f"Error in CarView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_FUEL_TYPE'}, status=400)
            except CarMileageUnit.DoesNotExist as ex:
                logger.error(f"Error in CarView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_MILEAGE_UNIT'}, status=400)
            
            car = CarService.update_car(car, car_brand, model, year, name, vin, registration, car_fuel_type, mileage, car_mileage_unit)
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.CAR', 'car_id': car.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarView put: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
    
    def delete(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            car_id = request.GET.get('car_id')

            if not car_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CAR_ID'}, status=400)
        
            user = get_user_by_id(request.user.id)
            success = CarService(user).delete_car_by_id(car_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.CAR'}, status=200)
        except Exception as ex:
            logger.error(f"Error in CarView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)