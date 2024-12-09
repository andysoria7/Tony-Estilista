# categorias/urls.py
from django.urls import path
from .views import VerCategoriasView, AltaCategoriaView, EditCategoriaView

urlpatterns = [
    path('ver-categorias/', VerCategoriasView.as_view(), name='ver-categorias'),
    path('alta-categoria/', AltaCategoriaView.as_view(), name='alta-categoria'),
    path('editar-categoria/<int:pk>/', EditCategoriaView.as_view(), name='editar-categoria'),
    # otras rutas...
]