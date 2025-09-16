from ..models import UserNotification, Notification
from django.contrib.auth.models import User
import logging

logger = logging.getLogger('lifie_backend')

class UserNotificationService:
    def __init__(self, user: User):
        self.user = user

    def get_notifications_for_user(self) -> list[UserNotification]:
        logger.info(f'Fetch notifications for user {self.user.username}')
        return UserNotification.objects.filter(user=self.user).order_by('-created_at')

    def get_unread_notifications_for_user(self) -> list[UserNotification]:
        logger.info(f'Fetch unread notifications for user {self.user.username}')
        return UserNotification.objects.filter(user=self.user, is_read=False).order_by('-created_at')

    def set_unread_notifications_as_read(self) -> list[UserNotification]:
        logger.info(f'Set unread notifications as read for user {self.user.username}')
        return UserNotification.objects.filter(user=self.user, is_read=False).update(is_read=True)
    
    def create_notification(self, notification_symbol: str, extra_info: str = '') -> UserNotification:
        logger.info(f'Create notification for user {self.user.username}')
        notification = Notification.objects.get(symbol=notification_symbol)
        return UserNotification.objects.create(
            user=self.user,
            notification=notification,
            extra_information=extra_info
        )
