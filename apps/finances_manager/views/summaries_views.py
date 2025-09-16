from rest_framework.decorators import api_view
from rest_framework.response import Response

from django.http import HttpRequest, HttpResponse

from ...utils.services import get_user_by_id, ResponseService, PDFService
from ..services.summaries_services import FinanceSummaryService, FinanceSummaryPDFService
from datetime import datetime
import logging

logger = logging.getLogger('lifie_backend')

class FinanceSummariesGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_expenses_for_accounts_from_date_range(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET

        date_from = request_data.get('date_from')
        date_to = request_data.get('date_to')
        lang = request_data.get('lang')
        user_id = request.user.id

        user = get_user_by_id(user_id)
        
        expenses_for_accounts = FinanceSummaryService(user, date_from, date_to, lang).get_expenses_from_accounts_for_user_by_dates_ranges()
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.ACCOUNTS_EXPENSES_SUMMARY', [expenses_for_accounts])
    
    @staticmethod
    @api_view(['GET'])
    def get_incomes_for_accounts_from_date_range(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET

        date_from = request_data.get('date_from')
        date_to = request_data.get('date_to')
        lang = request_data.get('lang')
        user_id = request.user.id

        user = get_user_by_id(user_id)
        
        incomes_for_accounts = FinanceSummaryService(user, date_from, date_to, lang).get_incomes_from_accounts_for_user_by_dates_ranges()
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.ACCOUNTS_INCOMES_SUMMARY', [incomes_for_accounts])
    
    @staticmethod
    @api_view(['GET'])
    def get_expenses_for_categories_from_date_range(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET

        date_from = request_data.get('date_from')
        date_to = request_data.get('date_to')
        lang = request_data.get('lang')
        user_id = request.user.id

        user = get_user_by_id(user_id)
        
        expenses_for_categories = FinanceSummaryService(user, date_from, date_to, lang).get_expenses_from_categories_for_user_by_dates_ranges()
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CATEGORIES_EXPENSES_SUMMARY', [expenses_for_categories])
    
    @staticmethod
    @api_view(['GET'])
    def get_incomes_for_categories_from_date_range(request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET

        date_from = request_data.get('date_from')
        date_to = request_data.get('date_to')
        lang = request_data.get('lang')
        user_id = request.user.id

        user = get_user_by_id(user_id)
        
        incomes_for_categories = FinanceSummaryService(user, date_from, date_to, lang).get_incomes_from_categories_for_user_by_dates_ranges()
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CATEGORIES_INCOMES_SUMMARY', [incomes_for_categories])
    
    @staticmethod
    @api_view(['GET'])
    def get_summary(request: HttpRequest) -> HttpResponse:
        user = get_user_by_id(request.user.id)
        request_data = request.GET

        return ResponseService().get_blob_response(FinanceSummaryPDFService(user, request).generate_summary(request_data))