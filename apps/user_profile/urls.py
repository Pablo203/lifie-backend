from django.urls import path
from .views.notification_views import NotificationView
from .views.user_profile_views import UserPreferencesView, UserPreferencesPut
from .views.dashboard_views import get_dashboard_finance_chart_info, get_dashboard_calendar_events

urlpatterns = [
    path('notifications/', NotificationView.as_view(), name='notification_view'),
    path('user-preferences/', UserPreferencesView.as_view(), name='user_preferences_view'),
    path(
        'user-preferences/update-profile-pic/',
        UserPreferencesPut.update_user_profile_picture,
        name='user_preferences_update_profile_picture'
    ),
    path(
        'dashboard/finance-chart/',
        get_dashboard_finance_chart_info,
        name='get_dashboard_chart_info'
    ),
    path('dashboard/calendar-events/', get_dashboard_calendar_events, name='get_dashboard_calendar_events')
]
