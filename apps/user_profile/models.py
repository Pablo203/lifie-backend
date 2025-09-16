from django.db import models
from django.contrib.auth.models import User
import uuid

class NotificationType(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class NotificationTitle(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=100)
    translation_text = models.CharField(max_length=150)

    def __str__(self):
        return self.name
    
class NotificationMessage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=100)
    translation_text = models.CharField(max_length=200)

    def __str__(self):
        return self.name
    
class Notification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    symbol = models.CharField(max_length=100, unique=True, default=None, null=True)
    type = models.ForeignKey(NotificationType, on_delete=models.SET_NULL, null=True)
    title = models.ForeignKey(NotificationTitle, on_delete=models.SET_NULL, null=True)
    message = models.ForeignKey(NotificationMessage, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f'{self.type.name} - {self.title.name} - {self.message.name}'

class UserNotification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    extra_information = models.CharField(max_length=300, default='')

    def __str__(self):
        return f"{self.notification.type} for {self.user.username}: {self.notification.message.name[:20]}"
    
class UserPreferences(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    preferences = models.JSONField()
    user_profile_picture_path = models.CharField(max_length=100, default=None, null=True)
    dark_theme_enabled = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username
