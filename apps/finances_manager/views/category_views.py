import json

from rest_framework.decorators import api_view
from rest_framework.views import APIView
from rest_framework.response import Response

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ..models import FinanceCategory
from ..serializers.serializers_dropdowns import FinanceCategoryDropdownSerializer
from ...utils.services import get_user_by_id, ResponseService

from ..services.category_services import FinanceCategoryService

import logging

logger = logging.getLogger('lifie_backend')

class FinanceCategoryGet:
    def __init__(self) -> None:
        pass

    @staticmethod
    @api_view(['GET'])
    def get_user_category_by_id(request, category_id: str) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user = get_user_by_id(request.user.id)
            category = FinanceCategoryService(user).get_category_by_id(category_id)
        except FinanceCategory.DoesNotExist as ex:
            logger.error(f"Error in get_user_category_by_id: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERROR.NOT_FOUND.CATEGORY', [])

        data = [{'user': category.user.id, 'name': category.name, 'color': category.color }]
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CATEGORY', data)

    @staticmethod
    @api_view(['GET'])
    def get_user_categories(request) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        user = get_user_by_id(request.user.id)
        try:
            categories = FinanceCategoryService(user).get_categories_for_user()
        except FinanceCategory.DoesNotExist as ex:
            logger.error(f"Error in get_user_categories: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERROR.NOT_FOUND.CATEGORY', [])

        
        serializer_data = FinanceCategoryDropdownSerializer(categories, many=True).data
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CATEGORIES', serializer_data)

    @staticmethod
    @api_view(['GET'])
    def get_user_category_by_name(request, category_name) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        data_to_return = []
        user = get_user_by_id(request.user.id)
        try:
            category = FinanceCategoryService(user).get_category_by_name(category_name)
        except FinanceCategory.DoesNotExist as ex:
            logger.error(f"Error in get_user_category_by_name: {str(ex)}")
            return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY', [])

    
        data_to_return = [{ 'id': category.id, 'name': category.name }]
        return ResponseService().get_success_response('__RESPONSES__.FETCHED.CATEGORY', data_to_return)

@method_decorator(csrf_exempt, name='dispatch')
class FinanceCategoryView(APIView):
    def get(self, request) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET
        user = get_user_by_id(request.user.id)

        order_fields = request_data.get('order_fields')

        if order_fields is not None:
            order_fields = order_fields.split(', ')

        categories = FinanceCategoryService(user).get_categories_for_user(order_fields)
        category_list = [
            {
                'id': category.id,
                'name': category.name,
                'color': category.color
            } for category in categories
        ]

        page = request_data.get('page', 1)
        per_page = request_data.get('per_page', 10)

        paginator = Paginator(category_list, per_page)

        try:
            category_page = paginator.page(page)
        except PageNotAnInteger:
            category_page = paginator.page(1)
        except EmptyPage:
            category_page = paginator.page(paginator.num_pages)

        return Response({
                'status': 200,
                'statusText': 'Success',
                'message': '__RESPONSES__.FETCHED.CATEGORIES',
                'errorMessage': '',
                'data': category_page.object_list,
                'pagination': {
                    'current_page': category_page.number,
                    'total_pages': paginator.num_pages,
                    'total_items': paginator.count,
                    'items_per_page': paginator.per_page,
                    'has_next': category_page.has_next(),
                    'has_previous': category_page.has_previous()
                }
            })

    def post(self, request) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            name = data.get('name')
            color = data.get('color')
            
            if not user_id or not name or not color:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_NAME'}, status=400)

            user = get_user_by_id(user_id)

            category = FinanceCategoryService(user).create_category_for_user(name, color)
            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.CATEGORY', 'category_id': category.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceCategoryView post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        
    def put(self, request) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            category_id = data.get('id')
            name = data.get('name')
            color = data.get('color')

            if not category_id or not name or not color:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CAT_ID_COLOR_ID_NAME'}, status=400)

            try:
                user = get_user_by_id(request.user.id)
                category = FinanceCategoryService(user).get_category_by_id(category_id)
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in FinanceCategoryView put: {str(ex)}")
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=404)

            category = FinanceCategoryService.update_category_for_user(category, name, color)
            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.CATEGORY', 'category_id': category.id}, status=200)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in FinanceCategoryView put: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in FinanceCategoryView put: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)

    def delete(self, request) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            category_id = request.GET.get('category_id')

            if not category_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.CATEGORY_ID'}, status=400)
            user = get_user_by_id(request.user.id)
            success = FinanceCategoryService(user).delete_category_by_id(category_id)
            if not success:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY'}, status=404)

            return Response({'message': '__RESPONSES__.SUCCESS.DELETED.CATEGORY'}, status=200)

        except Exception as ex:
            logger.error(f"Error in FinanceCategoryView delete: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)