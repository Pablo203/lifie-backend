from django.contrib.auth.models import User
from rest_framework.response import Response
from typing import Any
from lifie_backend.settings import ENCRYPTION_KEY
from cryptography.fernet import Fernet
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

cipher = Fernet(ENCRYPTION_KEY)

def encrypt_data(data: str) -> str:
    return cipher.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data: str) -> str:
    return cipher.decrypt(encrypted_data.encode()).decode()

def get_user_by_id(user_id: int) -> User:
    """
    Fetch a user by their ID. Raises User.DoesNotExist if the user is not found.
    """
    if (user_id == ''):
        return None
    return User.objects.get(id=user_id)

class ResponseService:
    def __init__(self):
        pass

    def get_success_response(self, message: str, data: Any = None) -> Response:
        return Response({
                'status': 200,
                'statusText': 'Success',
                'message': message,
                'errorMessage': '',
                'data': data
            })
    
    def get_error_response(self, error_message: str, data: Any = None) -> Response:
        return Response({
                'status': 404,
                'statusText': 'Error',
                'message': '',
                'errorMessage': error_message,
                'data': data
            })

    def get_user_not_found_response(self) -> Response:
        return Response({
                'status': 404,
                'statusText': 'Error',
                'message': '',
                'errorMessage': 'User not found',
                'data': None
            })
    
    def get_pagination_response(
                                self,
                                is_mobile: bool,
                                message: str,
                                page: int,
                                per_page: int,
                                data_list: Any
                            ) -> Response:
        if is_mobile:
            return Response({
                'status': 200,
                'statusText': 'Success',
                'message': message,
                'errorMessage': '',
                'data': data_list,
                'pagination': {
                    'current_page': 1,
                    'total_pages': 1,
                    'total_items': len(data_list),
                    'items_per_page': len(data_list),
                    'has_next': False,
                    'has_previous': False
                }
            })

        # page = request_data.get('page', 1)
        # per_page = request_data.get('per_page', 10)

        paginator = Paginator(data_list, per_page)

        try:
            data_page = paginator.page(page)
        except PageNotAnInteger:
            data_page = paginator.page(1)
        except EmptyPage:
            data_page = paginator.page(paginator.num_pages)

        return Response({
                'status': 200,
                'statusText': 'Success',
                'message': message,
                'errorMessage': '',
                'data': data_page.object_list,
                'pagination': {
                    'current_page': data_page.number,
                    'total_pages': paginator.num_pages,
                    'total_items': paginator.count,
                    'items_per_page': paginator.per_page,
                    'has_next': data_page.has_next(),
                    'has_previous': data_page.has_previous()
                }
            })
    
    def get_custom_response(
                            self,
                            status: int,
                            status_text: str,
                            message: str,
                            error_message: str,
                            data: Any = None
                        ) -> Response:
        return Response({
                'status': status,
                'statusText': status_text,
                'message': message,
                'errorMessage': error_message,
                'data': data
            })