import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import CarTicket, Car
from ..services import CarTicketService, CarService

from ..serializers.serializers import CarTicketSerializer

from ...utils.services import get_user_by_id, ResponseService
import logging

logger = logging.getLogger('lifie_backend')

class CarTicketGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_car_ticket_from_user_by_id(request: HttpRequest, car_ticket_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            car_ticket = CarTicketService(user).filter_car_ticket_for_user_by_id(car_ticket_id)
        except CarTicket.DoesNotExist as ex:
            logger.error(f"Error in get_car_inspection_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CAR_TICKET')
        
        serializer_data = CarTicketSerializer(car_ticket, many=True).data

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CAR_TICKET', serializer_data)
    
class CarTicketPost:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['POST'])
    def pay_car_ticket(request: HttpRequest, car_ticket_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = json.loads(request.body.decode("utf-8"))

        date_of_payment = request_data['date_of_payment']
        if date_of_payment is None or date_of_payment == '':
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.DATE_OF_PAYMENT')

        try:
            user = get_user_by_id(request.user.id)
            CAR_TICKET_SERVICE = CarTicketService(user)
            car_ticket = CAR_TICKET_SERVICE.get_car_ticket_for_user_by_id(car_ticket_id)
        except CarTicket.DoesNotExist as ex:
            logger.error(f"Error in get_car_inspection_from_user_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CAR_TICKET')
        
        CAR_TICKET_SERVICE.pay_car_ticket(car_ticket, date_of_payment)

        return ResponseService().get_success_response('__RESPONSES__.SUCCESS.CAR_TICKET')

@method_decorator(csrf_exempt, name='dispatch')
class CarTicketView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        user = get_user_by_id(request.user.id)

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        cars_tickets = CarTicketService(user).get_car_tickets_for_user(order_fields)

        cars_tickets_list = [
            {
                'id': cat_ticket.id,
                'car': cat_ticket.car.name,
                'price': cat_ticket.price,
                'date_of_ticket': cat_ticket.date_of_ticket,
                'date_of_payment': cat_ticket.date_of_payment,
                'date_to_pay': cat_ticket.date_to_pay,
                'is_paid': cat_ticket.is_paid,
            } for cat_ticket in cars_tickets
        ]

        is_mobile = request.headers.get('X-Client-Type') == 'mobile'

        return ResponseService().get_pagination_response(
                                                    is_mobile,
                                                    '__RESPONSES__.FETCHED.CARS_TICKETS',
                                                    request_data.get('page', 1),
                                                    request_data.get('per_page', 10),
                                                    cars_tickets_list
                                                )
    
    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            car_id = data.get('car')
            price = data.get('price')
            date_of_ticket = data.get('date_of_ticket')
            date_to_pay = data.get('date_to_pay')

            if not user_id or not car_id or not price or not date_of_ticket or not date_to_pay:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_CAR_PRICE_DATE_OF_TICKET_DATE_OF_PAYMENT_DATE_TO_PAY_IS_PAID'})
            
            try:
                user = get_user_by_id(user_id)
                car = CarService(user).get_car_for_user_by_id(car_id)
            except Car.DoesNotExist as ex:
                logger.error(f"Error in CarTicketView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_TICKET'}, status=400)
            
            car_ticket = CarTicketService(user).create_car_ticket_for_user(
                car,
                price,
                date_of_ticket,
                date_to_pay
            )

            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.CAR_TICKET', 'car_ticket_id': car_ticket.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarTicketView post: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
    
    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            car_ticket_id = data.get('id')

            car_id = data.get('car')
            price = data.get('price')
            date_of_ticket = data.get('date_of_ticket')
            date_to_pay = data.get('date_to_pay')

            if not car_id or not price or not date_of_ticket or not date_to_pay:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CAR_PRICE_DATE_OF_TICKET_DATE_OF_PAYMENT_DATE_TO_PAY_IS_PAID'})
            
            try:
                user = get_user_by_id(request.user.id)
                car_ticket = CarTicketService(user).get_car_inspection_for_user_by_id(car_ticket_id)
                car = CarService(user).get_car_for_user_by_id(car_id)
            except Car.DoesNotExist as ex:
                logger.error(f"Error in CarTicketView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR'}, status=400)
            except CarTicket.DoesNotExist as ex:
                logger.error(f"Error in CarTicketView post: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_TICKET'}, status=400)
            
            car_ticket = CarTicketService.update_car_ticket_for_user(
                car_ticket,
                car,
                price,
                date_of_ticket,
                date_to_pay
            )
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.CAR_TICKET', 'car_ticket_id': car_ticket.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarTicketView put: {str(ex)}")
            return Response({'detial': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
    
    def delete(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            car_ticket_id = request.GET.get('car_ticket_id')

            if not car_ticket_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CAR_TICKET_ID'}, status=400)
        
            user = get_user_by_id(request.user.id)
            success = CarTicketService(user).delete_car_ticket_by_id(car_ticket_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CAR_TICKET'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.CAR_TICKET'}, status=200)
        except Exception as ex:
            logger.error(f"Error in CarTicketView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)