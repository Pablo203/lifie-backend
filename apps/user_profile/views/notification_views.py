import json

from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from ..services.notification_services import UserNotificationService
from ...utils.services import get_user_by_id, ResponseService
import logging

logger = logging.getLogger('lifie_backend')

@method_decorator(csrf_exempt, name='dispatch')
class NotificationView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        request_data = request.GET

        user = get_user_by_id(request.user.id)
        get_unread = request_data.get('get_unread')

        if get_unread is None:
            user_notifications = UserNotificationService(user).get_notifications_for_user()
        else:
            if bool(int(get_unread)):
                user_notifications = UserNotificationService(user).get_unread_notifications_for_user()
            else:
                user_notifications = UserNotificationService(user).get_notifications_for_user()

        notifications_list = [
            {
                'id': user_notification.id,
                'type': user_notification.notification.type.name,
                'message': user_notification.notification.message.translation_text,
                'title': user_notification.notification.title.translation_text,
                'date': user_notification.created_at,
                'extra_info': user_notification.extra_information
            } for user_notification in user_notifications
        ]

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.NOTIFICATIONS', notifications_list)
    
    def post(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body.decode("utf-8"))

            user_id = request.user.id
            notification_symbol = data.get('notification_symbol')
            
            if not user_id or not notification_symbol:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID_MESS_TITLE_TYPE'}, status=400)

            user = get_user_by_id(user_id)

            notification = UserNotificationService(user).create_notification(notification_symbol)
            
            return Response({'detail': '__RESPONSES__.SUCCESS.CREATED.NOTIFICATION', 'notification_id': notification.id}, status=201)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in NotificationView post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
    
    def put(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            user_id = request.user.id

            if not user_id:
                return Response({'detail': '__RESPONSES__.ERRORS.REQUIRED.USER_ID'}, status=400)

            user = get_user_by_id(user_id)
            
            UserNotificationService(user).set_unread_notifications_as_read()

            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.NOTIFICATIONS'}, status=200)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in NotificationView post: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)