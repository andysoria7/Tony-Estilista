# usuarios/urls.py
from django.urls import path
from .views import LoginView, LogoutView, RegistroView, CambioContrasenaView, VerUsuariosView, AccesoNoAutorizadoView, AltaUsuarioView, EditUsuarioView, AccesoNoAutorizadoEditTurnoView, AccesoNoAutorizadoEliminarTurnoView, AccesoNoAutorizadoEditTurnoView2, ContactoView, OlvideMiContraseñaView, RestablecerContrasenaView, MisDatosPersonalesView, ActivarCuentaView, MisDatosView, GeoReferenciaClientesView

urlpatterns = [
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('registro/', RegistroView.as_view(), name='registro'),
    path('activar-cuenta/<str:token>/', ActivarCuentaView.as_view(), name='activar_cuenta'),
    path('cambiar-contrasenia/', CambioContrasenaView.as_view(), name='cambiar-contrasenia'),
    path('acceso-no-autorizado/', AccesoNoAutorizadoView.as_view(), name='acceso-no-autorizado'),
    path('acceso-no-autorizado-edicion-turno/', AccesoNoAutorizadoEditTurnoView.as_view(), name='acceso-no-autorizado-edicion-turno'),
    path('acceso-no-autorizado-eliminacion-turno/', AccesoNoAutorizadoEliminarTurnoView.as_view(), name='acceso-no-autorizado-eliminacion-turno'),
    path('acceso-no-autorizado-edicion-turno2/', AccesoNoAutorizadoEditTurnoView2.as_view(), name='acceso-no-autorizado-edicion-turno2'),
    path('ver-usuarios/', VerUsuariosView.as_view(), name='ver-usuarios'),
    path('alta-usuario/', AltaUsuarioView.as_view(), name='alta-usuario'),
    path('editar-usuario/<int:pk>/', EditUsuarioView.as_view(), name='editar-usuario'),
    path('contacto/', ContactoView.as_view(), name='contacto'),
    path('mis-datos-personales/', MisDatosPersonalesView.as_view(), name='mis-datos-personales'),
    path('mis-datos/', MisDatosView.as_view(), name='mis-datos'),
    path('georeferencia-clientes/', GeoReferenciaClientesView.as_view(), name='georeferencia-clientes'),
    
    # Para restablecer las contraseñas
    path('olvide-mi-contrasena/', OlvideMiContraseñaView.as_view(), name='olvide-mi-contrasena'),
    path('restablecer-contrasena/<str:token>/', RestablecerContrasenaView.as_view(), name='restablecer-contrasena'),
    # otras rutas...
]