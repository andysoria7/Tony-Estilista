# turnos/urls.py
from django.urls import path
from .views import VerMisTurnosViews, VerTurnosView, AltaTurnoView, EditTurnoView, BorrarTurnoView, AltaMiTurnoView, EditarMiTurnoView, BorrarMiTurnoView, VerClientesMasTurnosViews, VerPeluquerosMasTurnosViews, VerGananciasTurnosView, EliminarTurnosMasivosView, ManualUsuarioTurnoView, VerServiciosMasTurnosViews, FiltrarPeluquerosView

urlpatterns = [
    # Para los usuarios tipo "Cliente"
    path('ver-mis-turnos/', VerMisTurnosViews.as_view(), name='ver-mis-turnos'), # Para los usuarios tipo "Cliente" puedan ver cada uno sus turnos.
    path('alta-mi-turno/', AltaMiTurnoView.as_view(), name='alta-mi-turno'),
    path('editar-mi-turno/<int:pk>/', EditarMiTurnoView.as_view(), name='editar-mi-turno'),
    path('eliminar-mi-turno/<int:pk>/', BorrarMiTurnoView.as_view(), name='borrar-mi-turno'),
    path('filtrar-peluqueros/', FiltrarPeluquerosView.as_view(), name='filtrar_peluqueros'),
    
    # Para los usuarios tipo "Administrador y Peluquero"
    path('ver-turnos/', VerTurnosView.as_view(), name='ver-turnos'),
    path('alta-turno/', AltaTurnoView.as_view(), name='alta-turno'),
    path('editar-turno/<int:pk>/', EditTurnoView.as_view(), name='editar-turno'),
    path('eliminar-turno/<int:pk>/', BorrarTurnoView.as_view(), name='borrar-turno'),
    path('ver-clientes-mas-turnos/', VerClientesMasTurnosViews.as_view(), name='ver-clientes-mas-turnos'),
    path('ver-peluqueros-mas-turnos/', VerPeluquerosMasTurnosViews.as_view(), name='ver-peluqueros-mas-turnos'),
    path('ver-ganancias-turnos/', VerGananciasTurnosView.as_view(), name='ver-ganancias-turnos'),
     path('ver-servicios-mas-turnos/', VerServiciosMasTurnosViews.as_view(), name='ver-servicios-mas-turnos'),
    path('cancelar-turnos-masivos/', EliminarTurnosMasivosView.as_view(), name='cancelar-turnos-masivos'),
    path('manual-usuario-turno/', ManualUsuarioTurnoView.as_view(), name='manual-usuario-turno'),
    # otras rutas...
]