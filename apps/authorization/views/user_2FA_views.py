import json

import pyotp
import qrcode
from io import BytesIO
import base64

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

from django.http import HttpRequest

from ..models import TwoFactorAuthorizationOption
from ..services.user_service import GetUserService
from ..services.user_2FA_service import User2FAService
import logging

logger = logging.getLogger('lifie_backend')

@api_view(['GET'])
def get_2FA_methods(request: HttpRequest) -> Response:
    logger.info(f"User {request.user} accessed {request.path}")
    data_to_return = []
    try:
        options_2FA = User2FAService.get_2FA_options()
    except TwoFactorAuthorizationOption.DoesNotExist as ex:
        logger.error(f"Error in get_2FA_methods: {str(ex)}")
        return Response({
                'status': 404,
                'statusText': 'Error',
                'message': '',
                'errorMessage': '__RESPONSES__.OPTIONS NOT FETCHED',
                'data': data_to_return
            })
    data_to_return = [{ 'id': option.id, 'name': option.name } for option in options_2FA]
    return Response({
                'status': 200,
                'statusText': 'Success',
                'message': '__RESPONSES__.OPTIONS.FETCHED',
                'errorMessage': '',
                'data': data_to_return
            })

class User2FAView(APIView):
    def get(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        user = GetUserService().get_user_by_id(request.user.id)

        user_2fa = User2FAService(user).get_user_2FA()

        option_2FA = None
        if user_2fa.option_2FA is not None:
            option_2FA = user_2fa.option_2FA.id

        data_to_return = {
            'is_2fa_enabled': user_2fa.is_2FA_enabled,
            'option_2fa': option_2FA
        }

        return Response({
                'status': 200,
                'statusText': 'Success',
                'message': '__RESPONSES__.FETCHED.USER_2FA',
                'errorMessage': '',
                'data': [data_to_return]
            })
    
    def put(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)

            is_2fa_enabled = data.get('is2faEnabled')
            option_2fa = data.get('option2fa')

            if not option_2fa or is_2fa_enabled is None:
                return Response({'detail': '__RESPONSES__.ERRORS.NOT_FOUND.USER_2FA'}, status=404)
            
            user = GetUserService().get_user_by_id(request.user.id)

            user_2fa = User2FAService(user).update_user_2FA(is_2fa_enabled, option_2fa)

            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.USER_2FA', 'user_2fa_id': user_2fa.id, 'user_2fa_type': user_2fa.option_2FA.name, 'user_has_topt_secret': bool(user_2fa.totp_secret)}, status=200)
        except json.JSONDecodeError as ex:
            logger.error(f"Error in User2FAView put: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in User2FAView put: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)

class TOPTView(APIView):
    def get(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        user = GetUserService().get_user_by_id(request.user.id)
        secret = User2FAService(user).generate_topt_secret()
        totp = pyotp.TOTP(secret)
        email = GetUserService().get_user_email(user)
        qr_code_data = totp.provisioning_uri(email, issuer_name='Lifie')

        qr = qrcode.make(qr_code_data)
        buffer = BytesIO()
        qr.save(buffer, format='PNG')
        buffer.seek(0)
        
        base64_image = base64.b64encode(buffer.getvalue()).decode('utf-8')

        return Response({'qr_code': base64_image, 'qr_code_data': qr_code_data})

    def post(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        code = request.data.get('code')
        user = GetUserService.get_user_by_id(request.user.id)

        if User2FAService(user).verify_code(code):
            return Response({'verified': True})
        
        return Response({'verified': False})