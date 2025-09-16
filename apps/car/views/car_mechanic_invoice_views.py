import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import Car, CarMechanicInvoice
from ..services import CarService, CarMechanicInvoiceService

from ..serializers.serializers import CarMechanicInvoiceSerializer

from ...utils.services import get_user_by_id, ResponseService, FileService
import logging

logger = logging.getLogger('lifie_backend')

class CarMechanicInvoiceGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_car_mechanic_invoice_from_user_by_id(request: HttpRequest, car_mechanic_invoice_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            car_mechanic_invoice = CarMechanicInvoiceService(user).filter_car_mechanic_invoice_for_user_by_id(car_mechanic_invoice_id)
        except CarMechanicInvoice.DoesNotExist as ex:
            logger.error(f"Error in get_car_mechanic_invoice_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CAR_MECHANIC_INVOICE')
        
        serializer_data = CarMechanicInvoiceSerializer(car_mechanic_invoice, many=True).data

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR_MECHANIC_INVOICE', serializer_data)
    
    @staticmethod
    @api_view(['GET'])
    def get_car_mechanic_invoice_details(request: HttpRequest, car_mechanic_invoice_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            car_mechanic_invoice = CarMechanicInvoiceService(user).get_car_mechanic_invoice_for_user_by_id(car_mechanic_invoice_id)
        except CarMechanicInvoice.DoesNotExist as ex:
            logger.error(f"Error in get_car_mechanic_invoice_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CAR_MECHANIC_INVOICE')
        
        data = {
            'id': car_mechanic_invoice.id,
            'car': car_mechanic_invoice.car.name,
            'date_of_invoice': car_mechanic_invoice.date_of_invoice,
            'city_of_invoice': car_mechanic_invoice.city_of_invoice,
            'seller_name': car_mechanic_invoice.seller_name,
            'seller_address': car_mechanic_invoice.seller_address,
            'seller_nip': car_mechanic_invoice.seller_nip,
            'invoice_number': car_mechanic_invoice.invoice_number,
        }

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR_MECHANIC_INVOICE', [data])
    
    @staticmethod
    @api_view(['GET'])
    def get_car_mechanic_invoice_file(request: HttpRequest, car_mechanic_invoice_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        
        FileService(None, car_mechanic_invoice_id).get_file_from_AWS()
        return ResponseService().get_success_response('', None)

@method_decorator(csrf_exempt, name='dispatch')
class CarMechanicInvoiceView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        user = get_user_by_id(request.user.id)

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        car_mechanic_invoices = CarMechanicInvoiceService(user).get_car_mechanic_invoices_for_user(order_fields)

        cars_mechanic_invoices_list = [
            {
                'id': car_mechanic_invoice.id,
                'car': car_mechanic_invoice.car.name,
                'invoice_number': car_mechanic_invoice.invoice_number,
                'date_of_invoice': car_mechanic_invoice.date_of_invoice,
                'city_of_invoice': car_mechanic_invoice.city_of_invoice,
                'seller_name': car_mechanic_invoice.seller_name,
                'seller_address': car_mechanic_invoice.seller_address,
                'seller_nip': car_mechanic_invoice.seller_nip,
            } for car_mechanic_invoice in car_mechanic_invoices
        ]

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.CAR_MECHANIC_INVOICES',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    cars_mechanic_invoices_list
                                                )
    
    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            car_id = data.get('car')
            date_of_invoice = data.get('date_of_invoice')
            city_of_invoice = data.get('city_of_invoice')
            seller_name = data.get('seller_name')
            seller_address = data.get('seller_address')
            seller_nip = data.get('seller_nip')
            invoice_number = data.get('invoice_number')
            price = data.get('total_price')

            if not user_id or not car_id or not date_of_invoice or not city_of_invoice or not seller_name or not seller_address or not seller_nip or not invoice_number:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_CAR_DATE_OF_INVOICE_CITY_OF_INVOICE_SELLER_NAME_SELLER_ADDRESS_SELLER_NIP_INVOICE_NUBMER'})
            
            try:
                user = get_user_by_id(user_id)
                car = CarService(user).get_car_for_user_by_id(car_id)
            except Car.DoesNotExist as ex:
                logger.error(f"Error in CarMechanicInvoiceView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR'}, status=400)
            
            car_mechanic_invoice = CarMechanicInvoiceService(user).create_car_mechanic_invoice_for_user(
                car,
                date_of_invoice,
                city_of_invoice,
                seller_name,
                seller_address,
                seller_nip,
                invoice_number,
                price
            )

            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.CAR_MECHANIC_INVOICE', 'car_mechanic_invoice_id': car_mechanic_invoice.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarMechanicInvoiceView post: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            car_mechanic_invoice_id = data.get('id')

            car_id = data.get('car')
            date_of_invoice = data.get('date_of_invoice')
            city_of_invoice = data.get('city_of_invoice')
            seller_name = data.get('seller_name')
            seller_address = data.get('seller_address')
            seller_nip = data.get('seller_nip')
            invoice_number = data.get('invoice_number')
            price = data.get('total_price')

            if not car_id or not date_of_invoice or not city_of_invoice or not seller_name or not seller_address or not seller_nip or not invoice_number:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_CAR_DATE_OF_INVOICE_CITY_OF_INVOICE_SELLER_NAME_SELLER_ADDRESS_SELLER_NIP_INVOICE_NUBMER'})
            
            try:
                user = get_user_by_id(request.user.id)
                car_mechanic_invoice = CarMechanicInvoiceService(user).get_car_mechanic_invoice_for_user_by_id(car_mechanic_invoice_id)
                car = CarService(user).get_car_for_user_by_id(car_id)
            except Car.DoesNotExist as ex:
                logger.error(f"Error in CarMechanicInvoiceView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR'}, status=400)
            except CarMechanicInvoice.DoesNotExist as ex:
                logger.error(f"Error in CarMechanicInvoiceView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_MECHANIC_INVOICE'}, status=400)
            
            car_mechanic_invoice = CarMechanicInvoiceService.update_car_mechanic_invoice(
                car_mechanic_invoice,
                car,
                date_of_invoice,
                city_of_invoice,
                seller_name,
                seller_address,
                seller_nip,
                invoice_number,
                price
            )
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.CAR_MECHANIC_INVOICE', 'car_id': car.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarMechanicInvoiceView put: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
    
    def delete(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            car_mechanic_invoice_id = request.GET.get('car_mechanic_invoice_id')

            if not car_mechanic_invoice_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CAR_MECHANIC_INVOICE_ID'}, status=400)
        
            user = get_user_by_id(request.user.id)
            success = CarMechanicInvoiceService(user).delete_car_mechanic_invoice_by_id(car_mechanic_invoice_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_MECHANIC_INVOICE'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.CAR_MECHANIC_INVOICE'}, status=200)
        except Exception as ex:
            logger.error(f"Error in CarMechanicInvoiceView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)