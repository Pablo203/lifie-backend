from rest_framework.decorators import api_view
from rest_framework.response import Response

from django.http import HttpRequest

from ..serializers.serializers_dropdowns import FinanceCurrencyDropdownSerializer
from ...utils.services import ResponseService

from ..services.currency_services import FinanceCurrencyService

import logging

logger = logging.getLogger('lifie_backend')

class FinanceCurrencyGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_currencies(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        currencies = FinanceCurrencyService().get_currencies()
        serializer_data = FinanceCurrencyDropdownSerializer(currencies, many=True).data

        for data in serializer_data:
            data['name'] = f"{data['name']} - {data['symbol']}"

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CURRENCIES', serializer_data)