from django.contrib.auth.models import User

from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str

from .email_service import EmailService
from typing import Union
import logging

logger = logging.getLogger('lifie_backend')

class GetUserService:
    def __init__(self) -> None:
        pass

    def get_user_by_uid(self, uidb64):
        logger.info('Get user by uid')
        uid = force_str(urlsafe_base64_decode(uidb64))
        return User.objects.get(pk=uid)
    
    def get_user_by_id(self, user_id) -> Union[User, None]:
        logger.info('Get user by id')
        if user_id == '':
            return None
        return User.objects.get(id=user_id)
    
    def get_user_by_email(self, email):
        logger.info('Get user by email')
        return User.objects.get(email=email)

    def get_user_by_username(self, username: str):
        logger.info('Get user by username')
        return User.objects.get(username=username)

class UserService:
    def __init__(self, user: User) -> None:
        self.user = user

    @staticmethod
    def create_user(username: str, email: str, password: str, lang: str) -> User:
        logger.info('Create user')
        user = User.objects.create(
            username=username,
            email=email
        )

        user.is_active = False
        user.set_password(password)

        user.save()

        EmailService.send_verification_email(user, lang)

        return user
    
    def activate_user(self):
        logger.info('Activate user')
        self.user.is_active = True
        self.user.save()

    def change_user_password(self, password):
        logger.info('Change user password')
        self.user.set_password(password)
        self.user.save()
    
    def delete_user(self):
        logger.info('Delete user')
        self.user.delete()