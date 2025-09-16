import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import CarInsurance, Car
from ..services import CarInsuranceService, CarService

from ..serializers.serializers import CarInsuranceSerializer

from ...utils.services import get_user_by_id, ResponseService, get_bool_from_string, FileService
import logging

logger = logging.getLogger('lifie_backend')

class CarInsuranceGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_car_insurance_from_user_by_id(request: HttpRequest, car_insurance_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            car_insurance = CarInsuranceService(user).filter_car_insurance_for_user_by_id(car_insurance_id)
        except CarInsurance.DoesNotExist as ex:
            logger.error(f"Error in get_car_insurance_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CAR_INSURANCE')
        
        serializer_data = CarInsuranceSerializer(car_insurance, many=True).data

        if isinstance(serializer_data, list):
            file = FileService(user, car_insurance_id).get_file()
            if file is not None:
                serializer_data[0]['file'] = file.original_filename

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR_INSURANCE', serializer_data)
    
    @staticmethod
    @api_view(['GET'])
    def get_car_insurance_file(request: HttpRequest, car_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        user = get_user_by_id(request.user.id)
        try:
            car = CarService(user).get_car_for_user_by_id(car_id)
            insurance = CarInsuranceService(user).get_current_car_insurance(car)
        except Car.DoesNotExist:
            return ResponseService().get_success_response('', None)
        
        file = FileService(None, insurance.id).get_file_from_AWS()

        return ResponseService().get_blob_response(file)

@method_decorator(csrf_exempt, name='dispatch')
class CarInsuranceView(APIView):
    parser_classes = [MultiPartParser]
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        user = get_user_by_id(request.user.id)

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        cars_insurances = CarInsuranceService(user).get_car_insurance_for_user(order_fields)

        cars_insurances_list = [
            {
                'id': car_insurance.id,
                'car': car_insurance.car.name,
                'insurer': car_insurance.insurer,
                'date_from': car_insurance.date_from,
                'date_to': car_insurance.date_to,
                'oc': car_insurance.oc,
                'ac': car_insurance.ac,
                'nnw': car_insurance.nnw,
                'assistance': car_insurance.assistance,
                'amount': car_insurance.amount,
                'insurance_number': car_insurance.insurance_number,
                'phone_number': car_insurance.phone_number
            } for car_insurance in cars_insurances
        ]

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.CARS_INSURANCES',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    cars_insurances_list
                                                )
    
    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = request.POST
            file = request.FILES.get('file')

            user_id = request.user.id
            car_id = data.get('car')
            insurer = data.get('insurer')
            date_from = data.get('date_from')
            date_to = data.get('date_to')
            oc = get_bool_from_string(data.get('oc'))
            ac = get_bool_from_string(data.get('ac'))
            nnw = get_bool_from_string(data.get('nnw'))
            assistance = get_bool_from_string(data.get('assistance'))
            amount = data.get('amount')
            insurance_number = data.get('insurance_number')
            phone_number = data.get('phone_number')

            if not user_id or not car_id or not insurer or not date_from or not date_to or not amount or not insurance_number or not phone_number:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_CAR_INSURER_DATE_FROM_DATE_TO_AMOUNT'})
            
            try:
                user = get_user_by_id(user_id)
                car = CarService(user).get_car_for_user_by_id(car_id)
            except Car.DoesNotExist as ex:
                logger.error(f"Error in CarView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_INSURANCE'}, status=400)
            
            car_insurance = CarInsuranceService(user).create_car_insurance_for_user(
                car,
                insurer,
                date_from,
                date_to,
                oc,
                ac,
                nnw,
                assistance,
                amount,
                insurance_number,
                phone_number
            )

            FileService(file, car_insurance.id).handle_file_upload()

            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.CAR_INSURANCE', 'car_insurance_id': car_insurance.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarInsuranceView post: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = request.POST
            file = request.FILES.get('file')

            car_insurance_id = data.get('id')

            car_id = data.get('car')
            insurer = data.get('insurer')
            date_from = data.get('date_from')
            date_to = data.get('date_to')
            oc = get_bool_from_string(data.get('oc'))
            ac = get_bool_from_string(data.get('ac'))
            nnw = get_bool_from_string(data.get('nnw'))
            assistance = get_bool_from_string(data.get('assistance'))
            amount = data.get('amount')
            insurance_number = data.get('insurance_number')
            phone_number = data.get('phone_number')

            if not car_id or not insurer or not date_from or not date_to or not amount or not insurance_number or not phone_number:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CAR_INSURER_DATE_FROM_DATE_TO_AMOUNT'})
            
            try:
                user = get_user_by_id(request.user.id)
                car_insurance = CarInsuranceService(user).get_car_insurance_for_user_by_id(car_insurance_id)
                car = CarService(user).get_car_for_user_by_id(car_id)
            except Car.DoesNotExist as ex:
                logger.error(f"Error in CarInsuranceView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_INSURANCE'}, status=400)
            
            car_insurance = CarInsuranceService.update_car_insurance(
                car_insurance,
                car,
                insurer,
                date_from,
                date_to,
                oc,
                ac,
                nnw,
                assistance,
                amount,
                insurance_number,
                phone_number
            )
            
            FileService(file, car_insurance.id).handle_file_upload(True)
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.CAR_INSURANCE', 'car_insurance_id': car_insurance.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarInsuranceView put: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
    
    def delete(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            car_insurance_id = request.GET.get('car_insurance_id')

            if not car_insurance_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CAR_INSURANCE_ID'}, status=400)
        
            user = get_user_by_id(request.user.id)
            success = CarInsuranceService(user).delete_car_insurance_by_id(car_insurance_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_INSURANCE'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.CAR_INSURANCE'}, status=200)
        except Exception as ex:
            logger.error(f"Error in CarInsuranceView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)