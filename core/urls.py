from django.urls import path
from .views import HomeView, OurServicesView, AboutUsView, FaqFrecuencyView

urlpatterns = [
    # PAGINA DE INICIO
    path('', HomeView.as_view(), name='home'),
    
    # PAGINA DE NUESTROS SERVICIOS
    path('nuestros-servicios/', OurServicesView.as_view(), name='nuestros-servicios'),
    
    # PAGINA SOBRE NOSOTROS
    path('sobre-nosotros/', AboutUsView.as_view(), name='sobre-nosotros'),
    
    # PAGINA SOBRE PREGUNTAS FRECUENTES
    path('preguntas-frecuentes/', FaqFrecuencyView.as_view(), name='preguntas-frecuentes'),
]