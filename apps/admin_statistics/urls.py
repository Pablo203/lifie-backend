from django.urls import path
from .views import AdminStatisticGet

urlpatterns = [
    path('', AdminStatisticGet.get_admin_dashboard_data, name='get_admin_statistics_data'),
    path('check-admin/', AdminStatisticGet.check_if_user_is_admin, name='admin_statisctics_check_admin')
]