from django.urls import path
from .views import VatView

urlpatterns = [
    path('dropdowns/vats/', VatView.get_vats, name='get_vats_rates')
]