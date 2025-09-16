from django.contrib.auth.models import User

from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str

from django.utils.timezone import localtime, now, timedelta
from pytz import timezone

from ..models import UserInformation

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
        user_informations = UserInformation.objects.all()
        for user_information in user_informations:
            if user_information.email == email:
                return user_information.user
            
        raise User.DoesNotExist

    def get_user_by_username(self, username: str):
        logger.info('Get user by username')
        return User.objects.get(username=username)
    
    def get_user_email(self, user: User) -> str:
        user_information = UserInformation.objects.get(user=user)
        return user_information.email
    
    def get_user_referral_link(self, user: User) -> str:
        user_information = UserInformation.objects.get(user=user)
        return user_information.referral_link

class UserService:
    def __init__(self, user: User) -> None:
        self.user = user

    @staticmethod
    def create_user(username: str, email: str, password: str, lang: str,  referral_link: str, user_timezone: str='UTC') -> User:
        logger.info('Create user')
        user = User.objects.create(
            username=username
        )

        user.is_active = False
        user.set_password(password)

        user.save()

        user_information = UserInformation.objects.create(
            user=user,
            referral_link=referral_link
        )

        user_information.email = email
        user_information.save()

        expiry_time = localtime(now() + timedelta(days=1), timezone(user_timezone))

        EmailService.send_verification_email(user, lang, expiry_time)

        return user
    
    def log_last_login_time(self):
        self.user.last_login = now()
        self.user.save()
    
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