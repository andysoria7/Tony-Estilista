
# usuarios/views.py
from django.views.generic import TemplateView
from django.contrib.auth import logout
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views import View
from turnos.models import Turno
from .models import Usuario
from servicios.models import Servicio
from .forms import LoginForm, RegistroForm, CambioContrasenaForm, AltaUsuarioForm, EdicionUsuarioForm, ContactoForm, OlvidoContrasenaForm, RestablecerContrasenaForm, MisDatosPersonalesForm, MisDatosForm
from django.core.mail import send_mail
import uuid

# VISTA DE LOGIN
class LoginView(View):
    template_name = 'usuarios/login.html'
    intentos_maximos = 3  # Número de intentos antes de activar el captcha
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario ya está autenticado
        if 'nombre_usuario' in request.session:
            return redirect(reverse_lazy('home'))  # Redirigir a la página principal si ya está autenticado
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        # Restablecer el contador si es la primera vez que se accede al formulario
        if 'login_intentos' not in request.session:
            request.session['login_intentos'] = 0
        
        mostrar_captcha = request.session['login_intentos'] >= self.intentos_maximos
        form = LoginForm(mostrar_captcha=mostrar_captcha)
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        mostrar_captcha = request.session.get('login_intentos', 0) >= self.intentos_maximos
        form = LoginForm(request.POST, mostrar_captcha=mostrar_captcha)
        if form.is_valid():
            nombre_usuario = form.cleaned_data['nombre_usuario']
            contrasenia = form.cleaned_data['contrasenia']

            # Verifica si el nombre de usuario y la contraseña son correctos
            try:
                usuario = Usuario.objects.get(nombre_usuario=nombre_usuario)
                
                if not usuario.es_activo:
                    # Usuario inactivo
                    # form.add_error(None, 'Tu cuenta está inactiva. Contacta al administrador para más detalles.')
                    return redirect(reverse_lazy('login') + '?errorInactiveAccount')
                elif usuario.check_password(contrasenia):
                    # Autenticación exitosa
                    request.session['usuario_id'] = usuario.id
                    request.session['nombre_usuario'] = usuario.nombre_usuario
                    request.session['rol'] = usuario.rol
                    request.session['login_intentos'] = 0  # Reinicia los intentos al loguearse exitosamente
                    return redirect(reverse_lazy('home'))
                else:
                    # Contraseña incorrecta
                    # form.add_error(None, 'Por favor introduzca un nombre de usuario y una contraseña correctos. Tenga en cuenta que ambos campos son sensibles a mayúsculas/minúsculas.')
                    request.session['login_intentos'] += 1
                    return redirect(reverse_lazy('login') + '?errorUserOrPasswordIncorrect')
            except Usuario.DoesNotExist:
                # Usuario no existe
                # form.add_error(None, 'Por favor introduzca un nombre de usuario y una contraseña correctos. Tenga en cuenta que ambos campos son sensibles a mayúsculas/minúsculas.')
                request.session['login_intentos'] += 1
                return redirect(reverse_lazy('login') + '?errorUserOrPasswordIncorrect')
        # Renderiza la plantilla con el formulario y errores
        return render(request, self.template_name, {'form': form})

# VISTA DE LOGOUT
class LogoutView(View):
    def get(self, request, *args, **kwargs):
        # Limpia la sesión
        logout(request)
        return redirect(reverse_lazy('home'))  # Redirige a la página de inicio

    def post(self, request, *args, **kwargs):
        # Limpia la sesión
        logout(request)
        return redirect(reverse_lazy('home'))  # Redirige a la página de inicio

# VISTA DE REGISTRO DE USUARIOS
class RegistroView(View):
    template_name = 'usuarios/registro.html'
    
    def dispatch(self, request, *args, **kwargs):
        if 'nombre_usuario' in request.session:
            return redirect(reverse_lazy('home'))
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        form = RegistroForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = RegistroForm(request.POST)
        if form.is_valid():
            usuario = form.save(commit=False)
            usuario.es_activo = False  # El usuario no estará activo hasta que verifique su correo
            usuario.token = str(uuid.uuid4())  # Generar un token único para la activación
            usuario.save()

            # Enviar el correo de activación
            activation_link = request.build_absolute_uri(
                reverse_lazy('activar_cuenta', kwargs={'token': usuario.token})
            )
            send_mail(
                'Activación de cuenta',
                f'Haz clic en el siguiente enlace para activar tu cuenta: {activation_link}',
                'noreply@tu-sitio.com',
                [usuario.email],
                fail_silently=False,
            )
            return redirect(reverse_lazy('login') + '?successRegistedUser')  # Redirigir al login
        return render(request, self.template_name, {'form': form})

# VISTA PARA ACTIVAR LA CUENTA
class ActivarCuentaView(View):
    def get(self, request, token, *args, **kwargs):
        try:
            usuario = Usuario.objects.get(token=token)
            if not usuario.es_activo:
                usuario.es_activo = True  # Activar el usuario
                usuario.token = None  # Limpiar el token después de usarlo
                usuario.save()
                # Redirigir a la página de login con un mensaje de éxito
                return redirect(reverse_lazy('login') + '?successActivated')
            else:
                # Si el usuario ya está activo, redirigir a la página principal
                return redirect(reverse_lazy('home'))
        except Usuario.DoesNotExist:
            # Si el token no es válido, redirigir a un error o a la página principal
            return redirect(reverse_lazy('home') + '?errorActivated')

# VISTA DE CAMBIO DE CONTRASEÑA
class CambioContrasenaView(TemplateView):
    template_name = 'usuarios/cambiar-contrasenia.html'

    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            # Redirigir al login si no está autenticado
            return redirect(reverse_lazy('login'))
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context

    def get(self, request, *args, **kwargs):
        form = CambioContrasenaForm(usuario=self.get_usuario(request))
        return self.render_to_response({'form': form})

    def post(self, request, *args, **kwargs):
        form = CambioContrasenaForm(request.POST, usuario=self.get_usuario(request))
        if form.is_valid():
            nueva_contrasenia = form.cleaned_data['nueva_contrasenia']
            usuario = self.get_usuario(request)
            usuario.set_password(nueva_contrasenia)
            usuario.save()
            # messages.success(request, 'Tu contraseña ha sido cambiada exitosamente.')
            return redirect(reverse_lazy('home') + '?successChangedPassword')
        return self.render_to_response({'form': form})

    def get_usuario(self, request):
        # Obtener el usuario desde la sesión
        nombre_usuario = request.session.get('nombre_usuario')
        if nombre_usuario:
            try:
                return Usuario.objects.get(nombre_usuario=nombre_usuario)
            except Usuario.DoesNotExist:
                return None
        return None

#  VISTA DE ACCESO NO AUTORIZADO
class AccesoNoAutorizadoView(TemplateView):
    template_name = 'usuarios/acceso-no-autorizado.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            # Redirigir al login si no está autenticado
            return redirect(reverse_lazy('login'))
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context

#  VISTA DE ACCESO NO AUTORIZADO EDITAR MI TURNO (CLIENTES)
class AccesoNoAutorizadoEditTurnoView(TemplateView):
    template_name = 'usuarios/acceso-no-autorizado-edicion-turno.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            # Redirigir al login si no está autenticado
            return redirect(reverse_lazy('login'))
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context

#  VISTA DE ACCESO NO AUTORIZADO ELIMINAR MI TURNO (CLIENTES)
class AccesoNoAutorizadoEliminarTurnoView(TemplateView):
    template_name = 'usuarios/acceso-no-autorizado-eliminacion-turno.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            # Redirigir al login si no está autenticado
            return redirect(reverse_lazy('login'))
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context

#  VISTA DE ACCESO NO AUTORIZADO EDITAR TURNO (ADMINISTRADOR, PELUQUERO)
class AccesoNoAutorizadoEditTurnoView2(TemplateView):
    template_name = 'usuarios/acceso-no-autorizado-edicion-turno2.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            # Redirigir al login si no está autenticado
            return redirect(reverse_lazy('login'))
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context

# VISTA DE VER USUARIOS (ADMINISTRADOR Y PELUQUERO)
class VerUsuariosView(TemplateView):
    template_name = 'usuarios/ver-usuarios.html'

    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            # Redirigir al login si no está autenticado
            return redirect(reverse_lazy('login'))
        
         # Verificar el rol del usuario
        user_role = request.session.get('rol')
        if user_role not in ['Administrador' , 'Peluquero']:  # Puedes ajustar esto si el rol debe ser algo diferente
            # Redirigir a la página de acceso no autorizado si el rol no es el adecuado
            return redirect(reverse_lazy('acceso-no-autorizado'))
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context

    def get(self, request, *args, **kwargs):
        usuarios = Usuario.objects.all()  # Obtiene todos los usuarios
        context = self.get_context_data()
        context['usuarios'] = usuarios
        return render(request, self.template_name, context)

# VISTA DE ALTA USUARIO (ADMINISTRADOR)
class AltaUsuarioView(TemplateView):
    template_name = 'usuarios/alta-usuario.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            # Redirigir al login si no está autenticado
            return redirect(reverse_lazy('login'))
        
        # Verificar el rol del usuario
        user_role = request.session.get('rol')
        if user_role not in ['Administrador']:  # Puedes ajustar esto si el rol debe ser algo diferente
            # Redirigir a la página de acceso no autorizado si el rol no es el adecuado
            return redirect(reverse_lazy('acceso-no-autorizado'))
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context
    
    def get(self, request, *args, **kwargs):
        form = AltaUsuarioForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request, *args, **kwargs):
        form = AltaUsuarioForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(reverse_lazy('ver-usuarios') + '?successLoudUser')  # Redirigir al ver usuarios después de la alta exitosa
        return render(request, self.template_name, {'form': form})

# VISTA DE EDITAR USUARIO (ADMINISTRADOR)
class EditUsuarioView(TemplateView):
    template_name = 'usuarios/editar-usuario.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))

        # Verificar el rol del usuario
        user_role = request.session.get('rol')
        if user_role not in ['Administrador']:  # Solo los administradores pueden editar usuarios
            return redirect(reverse_lazy('acceso-no-autorizado'))
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context

    def get(self, request, *args, **kwargs):
        usuario_id = kwargs.get('pk')  # Obtener el id del usuario desde la URL
        usuario = Usuario.objects.get(id=usuario_id)  # Obtener el usuario correspondiente
        
        form = EdicionUsuarioForm(instance=usuario)  # Prellenar el formulario con los datos del usuario a editar
        context = self.get_context_data()
        context['form'] = form
        context['usuario'] = usuario
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        usuario_id = kwargs.get('pk')
        usuario = Usuario.objects.get(id=usuario_id)
        
        form = EdicionUsuarioForm(request.POST, instance=usuario)  # Pasa el formulario con los datos existentes

        if form.is_valid():
            form.save()  # Guarda los cambios en el usuario
            return redirect(reverse_lazy('ver-usuarios') + '?successEditUser')  # Redirigir después de la edición exitosa
        
        context = self.get_context_data()
        context['form'] = form
        return render(request, self.template_name, context)
    
# VISTA DE FORMULARIO DE CONTACTO
class ContactoView(TemplateView):
    template_name = 'usuarios/contacto.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context
    
    def get(self, request, *args, **kwargs):
        form = ContactoForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request, *args, **kwargs):
        form = ContactoForm(request.POST)
        if form.is_valid():
            # Extraer los datos del formulario
            nombre = form.cleaned_data['nombre']
            apellido = form.cleaned_data['apellido']
            email = form.cleaned_data['email']
            asunto = form.cleaned_data['asunto']
            
            # Componer el mensaje de correo en texto plano
            mensaje_texto = f"Nombre: {nombre}\nApellido: {apellido}\nCorreo: {email}\nAsunto: {asunto}"
            
            # Componer el mensaje de correo en formato HTML
            mensaje_html = f"""
            <html>
                <body>
                    <p><strong>Nombre:</strong> {nombre}</p>
                    <p><strong>Apellido:</strong> {apellido}</p>
                    <p><strong>Correo:</strong> {email}</p>
                    <p><strong>Asunto:</strong> {asunto}</p>
                </body>
            </html>
            """
            
            # Enviar el correo usando la función send_mail
            send_mail(
                subject=f"Nuevo mensaje de '{email}'" ,  # Asunto modificado
                message=mensaje_texto,  # Mensaje en texto plano como respaldo
                html_message=mensaje_html,  # Mensaje en HTML
                from_email=email,  # Dirección del remitente
                recipient_list=['andys7778@gmail.com'],  # Tu correo de destino
                fail_silently=False,
            )
            
            # Redirigir después de enviar el mensaje con éxito
            return redirect(reverse_lazy('home') + '?successSendMessage')
        
        return render(request, self.template_name, {'form': form})
    

# VISTA PARA OLVIDE MI CONTRASEÑA
class OlvideMiContraseñaView(TemplateView):
    template_name = 'usuarios/olvide-mi-contrasena.html'
    
    def get(self, request, *args, **kwargs):
        form = OlvidoContrasenaForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request, *args, **kwargs):
        form = OlvidoContrasenaForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            
            usuario = Usuario.objects.get(email=email)
            # Generar un token único para restablecer la contraseña
            token = str(uuid.uuid4())
            
            # Aquí puedes guardar el token en tu modelo de usuario o en un modelo separado
            usuario.token = token
            usuario.save()

            # Enviar el correo electrónico con el enlace para restablecer la contraseña
            send_mail(
                'Restablecimiento de contraseña',
                f'Haz clic en el siguiente enlace para restablecer tu contraseña: http://127.0.0.1:8000/usuarios/restablecer-contrasena/{token}',
                'noreply@tu-sitio.com',
                [usuario.email],
                fail_silently=False,
            )
            return redirect(reverse_lazy('home') + '?successSendLink')

        return render(request, self.template_name, {'form': form})

# VISTA PARA RESTABLECER LA CONTRASEÑA
class RestablecerContrasenaView(TemplateView):
    template_name = 'usuarios/restablecer-contrasena.html'

    def get(self, request, token, *args, **kwargs):
        form = RestablecerContrasenaForm()
        return render(request, self.template_name, {'form': form, 'token': token})

    def post(self, request, token, *args, **kwargs):
        form = RestablecerContrasenaForm(request.POST)
        if form.is_valid():
            nueva_contrasena = form.cleaned_data['nueva_contrasena']
            # Intentar encontrar el usuario por el token
            try:
                usuario = Usuario.objects.get(token=token)  # Guardar el token en el modelo
                usuario.set_password(nueva_contrasena)  # Cambia la contraseña
                usuario.token = None  # limpiar el token después de usarlo
                usuario.save()

                return redirect(reverse_lazy('home') + '?successUploadPassword')  # Redirige al inicio de sesión después de restablecer la contraseña

            except Usuario.DoesNotExist:
                # Aquí puedes manejar el caso en que el usuario no se encuentra
                return redirect(reverse_lazy('restablecer-contrasena', kwargs={'token': token}) + '?errorToken')

        return render(request, self.template_name, {'form': form, 'token': token})


# VISTA PARA EDITAR MIS DATOS PERSONALES (CLIENTE)
class MisDatosPersonalesView(TemplateView):
    template_name = 'usuarios/mis-datos-personales.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))

        # Verificar el rol del usuario
        user_role = request.session.get('rol')
        if user_role not in ['Cliente']:  # Solo los Clientes pueden editar sus propios datos personales
            return redirect(reverse_lazy('acceso-no-autorizado'))
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
            
        return context
    
    def get(self, request, *args, **kwargs):
        # Obtener el usuario actual autenticado
        usuario = Usuario.objects.get(nombre_usuario=request.session['nombre_usuario'])
        form = MisDatosPersonalesForm(instance=usuario)  # Pasar el usuario al formulario como instance
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        
        # Obtener el usuario actual autenticado
        usuario = Usuario.objects.get(nombre_usuario=request.session['nombre_usuario'])
        
        form = MisDatosPersonalesForm(request.POST, instance=usuario)  # Pasar el usuario al formulario como instance
        if form.is_valid():
            form.save()
            return redirect(reverse_lazy('home') + '?successDataPersonal')  # Redirigir después de actualizar exitosamente
        return render(request, self.template_name, {'form': form})


# VISTA PARA EDITAR MIS DATOS (ADMINISTRADOR, PELUQUERO)
class MisDatosView(TemplateView):
    template_name = 'usuarios/mis-datos.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))

        # Verificar el rol del usuario
        user_role = request.session.get('rol')
        if user_role not in ['Administrador', 'Peluquero']:  # Solo los Administradores y Peluqueros pueden editar sus propios datos personales
            return redirect(reverse_lazy('acceso-no-autorizado'))
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
            
        return context
    
    def get(self, request, *args, **kwargs):
        # Obtener el usuario actual autenticado
        usuario = Usuario.objects.get(nombre_usuario=request.session['nombre_usuario'])
        form = MisDatosForm(instance=usuario)  # Pasar el usuario al formulario como instance
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        
        # Obtener el usuario actual autenticado
        usuario = Usuario.objects.get(nombre_usuario=request.session['nombre_usuario'])
        
        form = MisDatosForm(request.POST, instance=usuario)  # Pasar el usuario al formulario como instance
        if form.is_valid():
            form.save()
            return redirect(reverse_lazy('home') + '?successDataPersonal')  # Redirigir después de actualizar exitosamente
        return render(request, self.template_name, {'form': form})


# VISTA DE GEOREFERENCIA DE CLIENTES (ADMINSITRADOR, PELUQUERO)
class GeoReferenciaClientesView(TemplateView):
    template_name = 'usuarios/georeferencia_clientes.html'

    def dispatch(self, request, *args, **kwargs):
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))

        user_role = request.session.get('rol')
        if user_role not in ['Administrador', 'Peluquero']:
            return redirect(reverse_lazy('acceso-no-autorizado'))

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context

    def get(self, request, *args, **kwargs):
        context = self.get_context_data(**kwargs)

        # Obtener filtros de estado, género y servicio
        estado_filtro = request.GET.get('estado')
        genero_filtro = request.GET.get('genero')
        servicio_filtro = request.GET.get('servicio')

        # Inicializar la queryset de usuarios clientes
        usuarios_clientes = Usuario.objects.filter(
            rol='Cliente',
            latitud__isnull=False,
            longitud__isnull=False
        )

        # Si hay filtro de género, filtrar los usuarios por género
        if genero_filtro:
            usuarios_clientes = usuarios_clientes.filter(genero=genero_filtro)

        # Si no hay filtros, obtener todos los usuarios clientes
        if not estado_filtro and not servicio_filtro:
            ubicaciones = [{
                'nombre': usuario.nombre,
                'apellido': usuario.apellido,
                'dni': usuario.dni,
                'fecha_nacimiento': usuario.fecha_nacimiento,
                'nombre_usuario': usuario.nombre_usuario,
                'email': usuario.email,
                'genero': usuario.genero,
                'telefono': usuario.telefono,
                'latitud': usuario.latitud,
                'longitud': usuario.longitud,
            } for usuario in usuarios_clientes]

        else:
            # Si hay filtros, obtener turnos que cumplan con los criterios
            turnos_filtrados = Turno.objects.filter(usuario__in=usuarios_clientes)

            if estado_filtro:
                turnos_filtrados = turnos_filtrados.filter(estado_turno=estado_filtro)

            if servicio_filtro:
                turnos_filtrados = turnos_filtrados.filter(servicios__id=servicio_filtro)

            # Usar `distinct` para asegurar que cada cliente aparezca una vez
            turnos_filtrados = turnos_filtrados.distinct()

            # Crear lista de ubicaciones basada en los turnos filtrados
            ubicaciones = [{
                'nombre': turno.usuario.nombre,
                'apellido': turno.usuario.apellido,
                'dni': turno.usuario.dni,
                'fecha_nacimiento': turno.usuario.fecha_nacimiento,
                'nombre_usuario': turno.usuario.nombre_usuario,
                'email': turno.usuario.email,
                'genero': turno.usuario.genero,
                'telefono': turno.usuario.telefono,
                'latitud': turno.usuario.latitud,
                'longitud': turno.usuario.longitud,
                'estado_turno': turno.estado_turno
            } for turno in turnos_filtrados]

        context['ubicaciones'] = ubicaciones
        context['servicios'] = Servicio.objects.filter(activo_servicio=True)

        return render(request, self.template_name, context)