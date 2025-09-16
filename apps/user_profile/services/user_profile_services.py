from django.contrib.auth.models import User

from ..models import UserPreferences
import logging

logger = logging.getLogger('lifie_backend')

class UserPreferencesService:
    def __init__(self, user: User):
        self.user = user

    def get_user_preferences(self) -> UserPreferences:
        logger.info(f'Fetch preferences for user {self.user.username}')
        return UserPreferences.objects.get(user=self.user)
    
    def create_user_preferences(self, lang: str) -> UserPreferences:
        logger.info(f'Create preferences for user {self.user.username}')
        return UserPreferences.objects.create(
            user=self.user,
            preferences={
                "language": lang,
                "profile_image_path": 'assets/img/profile-imgs/avataaars_1.png'
            },
            user_profile_picture_path='assets/img/profile-imgs/avataaars_1.png'
        )

    def update_user_preferences(self, preferences) -> UserPreferences:
        logger.info(f'Update preferences for user {self.user.username}')
        user_prefrences = UserPreferences.objects.get(user=self.user)
        user_prefrences.preferences = preferences
        user_prefrences.dark_theme_enabled = preferences['darkThemeEnabled']
        user_prefrences.save()

    def update_user_profile_picture(self, picture_path: str) -> UserPreferences:
        logger.info(f'Update picture for user {self.user.username}')
        user_prefrences = UserPreferences.objects.get(user=self.user)
        user_prefrences.user_profile_picture_path = picture_path
        user_prefrences.save()

