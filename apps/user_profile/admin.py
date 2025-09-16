from django.contrib import admin
from .models import NotificationType, NotificationTitle, NotificationMessage, Notification, \
    UserNotification, UserPreferences

# Register your models here.
admin.site.register(NotificationType)
admin.site.register(NotificationTitle)
admin.site.register(NotificationMessage)
admin.site.register(UserNotification)
admin.site.register(Notification)
admin.site.register(UserPreferences)