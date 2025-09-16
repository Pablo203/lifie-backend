from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers.serializers_dropdowns import VatDropdownSerializer
from .services import VatService, ResponseService

from django.http import HttpRequest
import logging

logger = logging.getLogger('lifie_backend')

class VatView:
    @staticmethod
    @api_view(['GET'])
    def get_vats(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        vats = VatService().get_vats()
        serializer_data = VatDropdownSerializer(vats, many=True).data

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CATEGORIES', serializer_data)