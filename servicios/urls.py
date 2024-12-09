# servicios/urls.py
from django.urls import path
from .views import VerServiciosView, AltaServicioView, EditServicioView

urlpatterns = [
    path('ver-servicios/', VerServiciosView.as_view(), name='ver-servicios'),
    path('alta-servicio/', AltaServicioView.as_view(), name='alta-servicio'),
    path('editar-servicio/<int:pk>/', EditServicioView.as_view(), name='editar-servicio'),
    # otras rutas...
]