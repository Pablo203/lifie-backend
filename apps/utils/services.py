from django.contrib.auth.models import User
from rest_framework.response import Response
from typing import Any

def get_user_by_id(user_id: int) -> User:
    """
    Fetch a user by their ID. Raises User.DoesNotExist if the user is not found.
    """
    if (user_id == ''):
        return None
    return User.objects.get(id=user_id)

def get_user_by_email(email: str) -> User:
    if email == '':
        return None
    return User.objects.get(email=email)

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
    
    def get_custom_response(self, status: int, status_text: str, message: str, error_message: str, data: Any = None) -> Response:
        return Response({
                'status': status,
                'statusText': status_text,
                'message': message,
                'errorMessage': error_message,
                'data': data
            })