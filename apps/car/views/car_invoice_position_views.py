import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import CarMechanicInvoice
from ..services import CarMechanicInvoiceService, CarInvoicePositionService

from ...utils.services import get_user_by_id, ResponseService
import logging

logger = logging.getLogger('lifie_backend')

class CarInvoicePositionGet:
    @staticmethod
    @api_view(['GET'])
    def get_car_mechanic_positions_details(request: HttpRequest, car_mechanic_invoice_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")

        try:
            user = get_user_by_id(request.user.id)
            invoice = CarMechanicInvoiceService(user).get_car_mechanic_invoice_for_user_by_id(car_mechanic_invoice_id)
        except CarMechanicInvoice.DoesNotExist as ex:
            logger.error(f"Error in CarInvoicePositionView post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_MECHANIC_INVOICE'}, status=400)
        
        car_invoice_positions = CarInvoicePositionService(user, invoice).get_positions_for_invoice()
        cars_mechanic_invoice_positions_list = [
            {
                'id': car_invoice_position.id,
                'amount': car_invoice_position.amount,
                'price': car_invoice_position.price,
                'vat': car_invoice_position.vat.name,
                'description': car_invoice_position.description,
                'mechanic_symb': car_invoice_position.mechanic_symb,
                'lp': car_invoice_position.lp,
            } for car_invoice_position in car_invoice_positions
        ]

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR_MECHANIC_INVOICE', cars_mechanic_invoice_positions_list)

@method_decorator(csrf_exempt, name='dispatch')
class CarInvoicePositionView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET

        user_id = request.user.id
        invoice_id = request_data.get('invoice_id')

        if not user_id or not invoice_id:
            return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_INVOICE_ID'})

        try:
            user = get_user_by_id(user_id)
            invoice = CarMechanicInvoiceService(user).get_car_mechanic_invoice_for_user_by_id(invoice_id)
        except CarMechanicInvoice.DoesNotExist as ex:
            logger.error(f"Error in CarInvoicePositionView post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_MECHANIC_INVOICE'}, status=400)
        
        car_invoice_positions = CarInvoicePositionService(user, invoice).get_positions_for_invoice()

        cars_mechanic_invoice_positions_list = [
            {
                'id': car_invoice_position.id,
                'amount': car_invoice_position.amount,
                'price': car_invoice_position.price,
                'vat': car_invoice_position.vat.id,
                'description': car_invoice_position.description,
                'mechanic_symb': car_invoice_position.mechanic_symb,
                'lp': car_invoice_position.lp,
            } for car_invoice_position in car_invoice_positions
        ]

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.CAR_INVOICE_POSITIONS',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    cars_mechanic_invoice_positions_list
                                                )
    
    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            invoice_id = data.get('invoiceID')
            positions = data.get('positionsData')

            if not user_id or not invoice_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_INVOICE_ID'})
            
            try:
                user = get_user_by_id(user_id)
                invoice = CarMechanicInvoiceService(user).get_car_mechanic_invoice_for_user_by_id(invoice_id)
            except CarMechanicInvoice.DoesNotExist as ex:
                logger.error(f"Error in CarInvoicePositionView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_MECHANIC_INVOICE'}, status=400)
            
            invoice_positions = CarInvoicePositionService(user, invoice).create_positions_for_invoice(positions)

            invoice_positions_ids = []

            for position in invoice_positions:
                invoice_positions_ids.append(position.id)

            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.CAR_MECHANIC_INVOICE_POSITIONS', 'car_mechanic_invoice_positions_ids': invoice_positions_ids}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarInspectionView post: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            invoice_id = data.get('invoiceID')
            positions = data.get('positionsData')

            if not user_id or not invoice_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_INVOICE_ID'})
            
            try:
                user = get_user_by_id(user_id)
                invoice = CarMechanicInvoiceService(user).get_car_mechanic_invoice_for_user_by_id(invoice_id)
            except CarMechanicInvoice.DoesNotExist as ex:
                logger.error(f"Error in CarInvoicePositionView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_MECHANIC_INVOICE'}, status=400)
            
            CarInvoicePositionService(user, invoice).update_positions_for_invoice(positions)

            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.CAR_MECHANIC_INVOICE_POSITIONS', 'car_mechanic_invoice_id': None}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarInspectionView post: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
