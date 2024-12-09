from datetime import datetime
from django.utils import timezone
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import TemplateView
from django.views import View
from .models import Turno, Usuario, Servicio
from .forms import AltaTurnoForm, EditarTurnoForm, AltaMiTurnoForm,EditarMiTurnoForm
from django.db.models import Count, Q, Sum
from django.core.mail import send_mail
from django.utils.translation import activate
from django.utils.dateformat import DateFormat
from django.http import JsonResponse
import locale

# VISTA DE VER TURNOS (ADMINISTRADOR, PELUQUERO)
class VerTurnosView(TemplateView):
    template_name = 'turnos/ver-turnos.html'
    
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
        turnos = Turno.objects.all()  # Obtiene todos los turnos
            
        context = self.get_context_data()
        context['turnos'] = turnos
        return render(request, self.template_name, context)


# VISTA ALTA DE TURNO (ADMINISTRADOR, PELUQUERO)
class AltaTurnoView(TemplateView):
    template_name = 'turnos/alta-turno.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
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
        form = AltaTurnoForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request, *args, **kwargs):
        form = AltaTurnoForm(request.POST)
        if form.is_valid():
            # Primero guardamos el objeto Turno sin relaciones ManyToMany
            turno = form.save(commit=False)  # Guarda sin hacer commit a la base de datos
            
            # Calcula el precio total aquí antes de guardar
            servicios = form.cleaned_data.get('servicios', [])
            turno.precio_total = sum(servicio.precio_servicio for servicio in servicios)
            turno.save()  # Guarda el objeto Turno, ahora tiene un ID
            
            # Ahora puedes guardar las relaciones de ManyToManyField
            form.save_m2m()  # Guarda las relaciones de ManyToManyField
            
            # Enviar correo de confirmación si el turno está aprobado, completado o pendiente
            if turno.estado_turno in ['aprobado', 'completado', 'pendiente']:
                self.enviar_correo(turno)

            # Opcional: mensajes de éxito
            # messages.success(request, 'El Turno se ha dado de alta exitosamente.')
            return redirect(reverse_lazy('ver-turnos') + '?successLoudShift')
        
        return render(request, self.template_name, {'form': form})


    def enviar_correo(self, turno):
        # Activar el idioma español para el contexto
        activate('es')  # Asegura que el idioma sea español en este contexto
        
        # Configurar la localización de Python para que use español
        locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')  # Esto asegura que 'strftime' devuelva los meses en español
        
        # Obtener datos del cliente
        cliente_email = turno.usuario.email
        cliente_nombre = turno.usuario.nombre
        peluquero_nombre = turno.peluquero.nombre  # Asumiendo que 'peluquero' es una FK de Turno
        
        # Formatear la fecha del turno en el formato deseado (día, mes, año)
        fecha_formateada = turno.fecha_turno.strftime('%d de %B de %Y')

        # Detalles de los servicios
        servicios = ", ".join([servicio.nombre_servicio for servicio in turno.servicios.all()])

        if turno.estado_turno == 'aprobado':
            # Crear el mensaje con más detalles
            subject = "Tu turno ha sido aprobado"
            message = f"""
            Estimado/a {cliente_nombre},

            Tu turno para el {fecha_formateada}, a las {turno.hora_turno} hs. Ha sido aprobado.

            Detalles de tu Turno:
            - Fecha del Turno: {fecha_formateada}
            - Hora del Turno: {turno.hora_turno} hs
            - Servicios Seleccionados: {servicios}
            - Peluquero Asignado: {peluquero_nombre}
            - Precio Total: ${turno.precio_total}

            ¡Te esperamos!
            
            Tony Estilista
            """
        
        elif turno.estado_turno == 'pendiente':
            subject = "Nuevo turno pendiente asignado a ti"
            message = f"""
            Estimado/a {cliente_nombre},

            Tu turno para el {fecha_formateada}, a las {turno.hora_turno} hs. Se ha solicitado con los siguientes detalles.

            Detalles de tu Turno:
            - Fecha del Turno: {fecha_formateada}
            - Hora del Turno: {turno.hora_turno} hs
            - Servicios Realizados: {servicios}
            - Peluquero Asignado: {peluquero_nombre}
            - Precio Total: ${turno.precio_total}

            ¡Te esperamos!
            
             Tony Estilista
            """
        
        elif turno.estado_turno == 'completado':
            subject = "Tu turno ha sido completado"
            message = f"""
            Estimado/a {cliente_nombre},

            Tu turno para el {fecha_formateada}, a las {turno.hora_turno} hs. Ha sido completado.

            Detalles de tu Turno:
            - Fecha del Turno: {fecha_formateada}
            - Hora del Turno: {turno.hora_turno} hs
            - Servicios Realizados: {servicios}
            - Peluquero Asignado: {peluquero_nombre}
            - Precio Total: ${turno.precio_total}

            ¡Gracias por elegirnos!
            
             Tony Estilista
            """

        # Enviar el correo
        send_mail(
            subject,
            message,
            None,  # Este campo se omite para que use DEFAULT_FROM_EMAIL (Correo del remitente)
            [cliente_email],  # Correo del cliente
            fail_silently=False,
        )

# VISTA EDICION DE TURNO (ADMINISTRADOR, PELUQUERO)
class EditTurnoView(TemplateView):
    template_name = 'turnos/editar-turno.html'
    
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
        turno_id = kwargs.get('pk')
        turno = get_object_or_404(Turno, id=turno_id)
        
        if turno.estado_turno == ['completado', 'cancelado']:
            return redirect(reverse_lazy('acceso-no-autorizado-edicion-turno2'))

        form = EditarTurnoForm(instance=turno)
        context = self.get_context_data()
        context['form'] = form
        context['turno'] = turno
        return render(request, self.template_name, context)
    
    def post(self, request, *args, **kwargs):
        turno_id = kwargs.get('pk')
        turno = get_object_or_404(Turno, id=turno_id)

        if turno.estado_turno in ['completado', 'cancelado']:
            return redirect(reverse_lazy('acceso-no-autorizado-edicion-turno2'))

        form = EditarTurnoForm(request.POST, instance=turno)

        if form.is_valid():
            # Obtener los datos del formulario
            fecha_turno = form.cleaned_data['fecha_turno']
            hora_turno = form.cleaned_data['hora_turno']
            usuario = turno.usuario  # Acceder al usuario directamente desde el objeto 'turno'
            turno_id = turno.id  # El ID del turno que se está editando

            # Validación de conflictos de turno para el cliente (usuario)
            turno_existente_cliente = Turno.objects.filter(
                fecha_turno=fecha_turno,
                hora_turno=hora_turno,
                usuario=usuario,  # El cliente debe ser el mismo
                estado_turno__in=['pendiente', 'aprobado']  # Solo validamos los turnos pendientes o aprobados
            ).exclude(id=turno_id).exists()

            if turno_existente_cliente:
                # Si ya existe un turno para ese cliente en esa fecha y hora, redirigir con un mensaje de error
                return redirect(reverse_lazy('editar-turno', kwargs={'pk': turno.id}) + '?errorTurnEditExist')
            
            # Actualizar servicios y calcular precio total
            servicios = form.cleaned_data.get('servicios', [])
            turno.precio_total = sum(servicio.precio_servicio for servicio in servicios)

            # Guarda los cambios en el turno
            form.save(commit=False)  # Guarda sin hacer commit a la base de datos
            turno.save()  # Guarda el objeto Turno actualizado

            # Ahora puedes guardar las relaciones de ManyToManyField
            form.save_m2m()  # Guarda las relaciones de ManyToManyField
            
            # Enviar correo si el turno ha sido aprobado o completado
            if turno.estado_turno in ['aprobado', 'completado']:
                self.enviar_correo(turno)

            return redirect(reverse_lazy('ver-turnos') + '?successEditShift')

        # Renderizar la página con el formulario y los errores si no es válido
        context = self.get_context_data()
        context['form'] = form
        context['turno'] = turno
        return render(request, self.template_name, context)
    
    def enviar_correo(self, turno):
        # Activar el idioma español para el contexto
        activate('es')  # Asegura que el idioma sea español en este contexto
        
        # Configurar la localización de Python para que use español
        locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')  # Esto asegura que 'strftime' devuelva los meses en español
        
        cliente_email = turno.usuario.email
        cliente_nombre = turno.usuario.nombre
        peluquero_nombre = turno.peluquero.nombre  # Asumiendo que 'peluquero' es una FK de Turno
        
        # Formatear la fecha del turno en el formato deseado (día, mes, año)
        fecha_formateada = turno.fecha_turno.strftime('%d de %B de %Y')

        # Detalles de los servicios
        servicios = ", ".join([servicio.nombre_servicio for servicio in turno.servicios.all()])

        if turno.estado_turno == 'aprobado':
            subject = "Tu turno ha sido aprobado"
            message = f"""
            Estimado/a {cliente_nombre},

            Tu turno para el {fecha_formateada}, a las {turno.hora_turno} hs. Ha sido aprobado.

            Detalles de tu Turno:
            - Fecha del Turno: {fecha_formateada}
            - Hora del Turno: {turno.hora_turno} hs
            - Servicios Seleccionados: {servicios}
            - Peluquero Asignado: {peluquero_nombre}
            - Precio Total: ${turno.precio_total}

            ¡Te esperamos!
            
             Tony Estilista
            """
        
        elif turno.estado_turno == 'completado':
            subject = "Tu turno ha sido completado"
            message = f"""
            Estimado/a {cliente_nombre},

            Tu turno para el {fecha_formateada}, a las {turno.hora_turno} hs. Ha sido completado.

            Detalles de tu Turno:
            - Fecha del Turno: {fecha_formateada}
            - Hora del Turno: {turno.hora_turno} hs
            - Servicios Realizados: {servicios}
            - Peluquero Asignado: {peluquero_nombre}
            - Precio Total: ${turno.precio_total}

            ¡Gracias por elegirnos!
            
             Tony Estilista
            """
        
        send_mail(
            subject,
            message,
            None,  # Este campo se omite para que use DEFAULT_FROM_EMAIL (Correo del remitente)
            [cliente_email],  # Correo del cliente
            fail_silently=False,
        )

# VISTA ELIMINACION DE TURNO (ADMINISTRADOR, PELUQUERO)
class BorrarTurnoView(View):
    def post(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))
        
        # Verificar el rol del usuario
        user_role = request.session.get('rol')
        if user_role not in ['Administrador', 'Peluquero']:  # Solo los administradores pueden eliminar turnos
            return redirect(reverse_lazy('acceso-no-autorizado'))
        
        turno_id = kwargs.get('pk')  # Obtener el id del turno desde la URL
        turno = get_object_or_404(Turno, id=turno_id)  # Obtiene el turno o muestra un 404 si no existe
        
        # Verificar que el estado del turno Completado
        if turno.estado_turno in ['completado']:
            return redirect(reverse_lazy('acceso-no-autorizado-eliminacion-turno'))  # Redirigir si el turno ya no puede ser editado
        
        # Cambiar el estado a 'Cancelado' en lugar de eliminar el turno
        turno.estado_turno = 'cancelado'
        
        # Obtener el usuario que está cancelando el turno
        usuario_id = request.session.get('usuario_id')  # Obtener el ID del usuario de la sesión
        if usuario_id:
            usuario_actual = get_object_or_404(Usuario, id=usuario_id)  # Obtener el objeto Usuario
            turno.usuario_cambio_estado = usuario_actual  # Asignar el usuario que cambió el estado
            turno.fecha_cambio_estado = timezone.now()  # Establecer la fecha y hora actuales
            
        turno.save()  # Guardar los cambios en la base de datos
        
        # Enviar correo si el turno ha sido cancelado
        if turno.estado_turno in ['cancelado']:
            self.enviar_correo(turno)
                
        # messages.success(request, 'El turno ha sido cancelado exitosamente.')
        return redirect(reverse_lazy('ver-turnos') + '?successDeleteShift')  # Redirigir después de la eliminación
    
    def enviar_correo(self, turno):
        # Activar el idioma español para el contexto
        activate('es')  # Asegura que el idioma sea español en este contexto
        
        # Configurar la localización de Python para que use español
        locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')  # Esto asegura que 'strftime' devuelva los meses en español
        
        cliente_email = turno.usuario.email
        cliente_nombre = turno.usuario.nombre
        peluquero_nombre = turno.peluquero.nombre  # Asumiendo que 'peluquero' es una FK de Turno
        
        # Formatear la fecha del turno en el formato deseado (día, mes, año)
        fecha_formateada = turno.fecha_turno.strftime('%d de %B de %Y')
        
        if turno.estado_turno == 'cancelado':
            # Detalles de los servicios
            servicios = ", ".join([servicio.nombre_servicio for servicio in turno.servicios.all()])

            # Crear el mensaje con más detalles
            subject = "Tu turno ha sido cancelado"
            message = f"""
            Estimado/a {cliente_nombre},

            Tu turno para el {fecha_formateada}, a las {turno.hora_turno} hs, ha sido cancelado.

            Detalles de tu Turno:
            - Fecha del Turno: {fecha_formateada}
            - Hora del Turno: {turno.hora_turno} hs
            - Servicios Seleccionados: {servicios}
            - Peluquero Asignado: {peluquero_nombre}
            - Precio Total: ${turno.precio_total}

            ¡Saludos cordiales!
            
             Tony Estilista
            """
        
        send_mail(
            subject,
            message,
            None,  # Este campo se omite para que use DEFAULT_FROM_EMAIL (Correo del remitente)
            [cliente_email],  # Correo del cliente
            fail_silently=False,
        )

# VISTA CLIENTES CON MAS TURNOS COMPLETADOS (ADMINISTRADOR, PELUQUERO)
class VerClientesMasTurnosViews(TemplateView):
    template_name = 'turnos/ver-clientes-mas-turnos.html'
    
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
        selected_month = request.GET.get('month', None)
        selected_year = request.GET.get('year', None)

        # Convertir el mes y el año seleccionados a números enteros
        if selected_month and selected_month.isdigit():
            selected_month = int(selected_month)
        else:
            selected_month = None

        if selected_year and selected_year.isdigit():
            selected_year = int(selected_year)
        else:
            selected_year = None
        
        filter_conditions = Q(turnos__estado_turno='completado')

        if selected_month:
            filter_conditions &= Q(turnos__fecha_turno__month=selected_month)

        if selected_year:
            filter_conditions &= Q(turnos__fecha_turno__year=selected_year)

        # Obtener usuarios que tienen turnos completados filtrados por mes y año
        self.usuarios = Usuario.objects.annotate(
            turnos_completados=Count('turnos', filter=filter_conditions)
        ).filter(turnos_completados__gt=0).order_by('-turnos_completados')
        
        generado_por = self.usuario_genero_pdf_clientes(request) # Se agrego la nueva funcion para ver que usuario genero el pdf

        context = self.get_context_data(**kwargs)
        context['usuarios'] = self.usuarios
        context['months'] = [
            {'number': i, 'name': month} for i, month in enumerate([
                "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"], start=1)
        ]
        context['years'] = list(range(2020, datetime.now().year + 1))  # Ajusta el rango de años según sea necesario
        context['generado_por']= generado_por  # Asegúrarse de que esto esté presente para el contexto
        
        return self.render_to_response(context)
    
    # Funcion para mostrar quien genero el pdf
    def usuario_genero_pdf_clientes(self, request):
        usuario_id = request.session.get('usuario_id')
        if usuario_id:
            usuario = Usuario.objects.get(id=usuario_id)  # Reemplaza con tu modelo de usuario
            return f"{usuario.nombre} {usuario.apellido}"  # Asegúrate de tener estos campos
        return "Desconocido"

# VISTA PELUQUEROS CON MAS TURNOS COMPLETADOS (ADMINISTRADOR, PELUQUERO)
class VerPeluquerosMasTurnosViews(TemplateView):
    template_name = 'turnos/ver-peluqueros-mas-turnos.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))
        
        # Verificar el rol del usuario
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
        selected_month = request.GET.get('month', None)
        selected_year = request.GET.get('year', None)

        # Convertir el mes y el año seleccionados a números enteros
        if selected_month and selected_month.isdigit():
            selected_month = int(selected_month)
        else:
            selected_month = None

        if selected_year and selected_year.isdigit():
            selected_year = int(selected_year)
        else:
            selected_year = None
        
        # Filtrar peluqueros por turnos completados, mes y año
        filter_conditions = Q(turnos_peluquero__estado_turno='completado')

        if selected_month:
            filter_conditions &= Q(turnos_peluquero__fecha_turno__month=selected_month)

        if selected_year:
            filter_conditions &= Q(turnos_peluquero__fecha_turno__year=selected_year)

        # Obtener peluqueros que tienen turnos completados filtrados por mes y año
        self.peluqueros = Usuario.objects.filter(
            turnos_peluquero__estado_turno='completado'
        ).annotate(
            turnos_completados=Count('turnos_peluquero', filter=filter_conditions)
        ).filter(turnos_completados__gt=0).order_by('-turnos_completados')
        
        generado_por = self.usuario_genero_pdf_peluqueros(request) # Se agrego la nueva funcion para ver que usuario genero el pdf
        
        # Agregar los peluqueros al contexto de la respuesta
        context = self.get_context_data(**kwargs)
        context['peluqueros'] = self.peluqueros
        context['months'] = [
            {'number': i, 'name': month} for i, month in enumerate([
                "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"], start=1)
        ]
        context['years'] = list(range(2020, datetime.now().year + 1))  # Cambiar según sea necesario
        
        context['generado_por']= generado_por  # Asegúrarse de que esto esté presente para el contexto
        
        return self.render_to_response(context)
    
    # Funcion para mostrar quien genero el pdf
    def usuario_genero_pdf_peluqueros(self, request):
        usuario_id = request.session.get('usuario_id')
        if usuario_id:
            usuario = Usuario.objects.get(id=usuario_id)  # Reemplaza con tu modelo de usuario
            return f"{usuario.nombre} {usuario.apellido}"  # Asegúrate de tener estos campos
        return "Desconocido"

# VISTA DE ESTADISTICAS DE GANANCIAS (ADMINISTRADOR, PELUQUERO)
class VerGananciasTurnosView(TemplateView):
    template_name = 'turnos/ver-ganancias-turnos.html'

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

        selected_month = self.request.GET.get('month', None)
        selected_year = self.request.GET.get('year', None)

        if selected_month and selected_month.isdigit():
            selected_month = int(selected_month)
        else:
            selected_month = None

        if selected_year and selected_year.isdigit():
            selected_year = int(selected_year)
        else:
            selected_year = None

        # Filtrar turnos completados por mes y año
        filter_conditions = Q(estado_turno='completado')
        if selected_month:
            filter_conditions &= Q(fecha_turno__month=selected_month)
        if selected_year:
            filter_conditions &= Q(fecha_turno__year=selected_year)

        # Sumar los precios totales de los turnos filtrados
        total_ganancias = Turno.objects.filter(filter_conditions).aggregate(total_precio=Sum('precio_total'))['total_precio'] or 0
        
        generado_por = self.usuario_genero_pdf_ganancias(request) # Se agrego la nueva funcion para ver que usuario genero el pdf
        
        context['total_ganancias'] = total_ganancias

        # Crear datos para el gráfico de ganancias
        ganancias_por_mes = Turno.objects.filter(filter_conditions).values('fecha_turno__month').annotate(total_mes=Sum('precio_total')).order_by('fecha_turno__month')

        context['ganancias_labels'] = ', '.join([str(ganancia['fecha_turno__month']) for ganancia in ganancias_por_mes])
        context['ganancias_data'] = ', '.join([str(ganancia['total_mes']) for ganancia in ganancias_por_mes])

        context['months'] = [
            {'number': i, 'name': month} for i, month in enumerate([
                "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"], start=1)
        ]
        context['years'] = list(range(2020, datetime.now().year + 1))
        
        context['generado_por']= generado_por  # Asegúrarse de que esto esté presente para el contexto

        # Detalles de los turnos para generar PDF
        turnos_detalles = Turno.objects.filter(filter_conditions).prefetch_related('servicios')

        turnos_data = []
        for turno in turnos_detalles:
            # Obtener los servicios correspondientes para este turno
            servicios = ", ".join([servicio.nombre_servicio for servicio in turno.servicios.all()])
            turnos_data.append({
                'cliente': turno.usuario.nombre_usuario,
                'fecha': turno.fecha_turno.strftime('%d/%m/%Y'),
                'precio': turno.precio_total,
                'servicios': servicios
            })

        # Ahora pasamos los detalles al contexto para el gráfico
        context['turnos_detalles_labels'] = ', '.join([turno['cliente'] for turno in turnos_data])
        context['turnos_detalles_data'] = ', '.join([str(turno['precio']) for turno in turnos_data])
        context['turnos_detalles_fechas'] = ', '.join([turno['fecha'] for turno in turnos_data])
        context['turnos_detalles_servicios'] = '; '.join([turno['servicios'] for turno in turnos_data])

        return self.render_to_response(context)
    
    # Funcion para mostrar quien genero el pdf de ganancias
    def usuario_genero_pdf_ganancias(self, request):
        usuario_id = request.session.get('usuario_id')
        if usuario_id:
            usuario = Usuario.objects.get(id=usuario_id)  # Reemplaza con el modelo de usuario
            return f"{usuario.nombre} {usuario.apellido}"  # Asegúrarse de tener estos campos
        return "Desconocido"

# VISTA DE ESTADISTICAS DE SERVICIOS MAS SOLICITADOS EN TURNOS COMPLETADOS (ADMINISTRADOR, PELUQUERO)
class VerServiciosMasTurnosViews(TemplateView):
    template_name = 'turnos/ver-servicios-mas-turnos.html'

    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))
        
        # Verificar el rol del usuario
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

    def get(self, request):
        # Definir meses y años para el filtro
        months = [
            {'number': i, 'name': month} for i, month in enumerate([
                "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"], start=1)
        ]
        years = list(range(2020, datetime.now().year + 1))

        # Obtener los valores del mes y año del request
        month = request.GET.get('month')
        year = request.GET.get('year')

        # Definir condiciones de filtro
        filter_conditions = Q(estado_turno='completado')

        # Comprobar si se ha seleccionado un mes y/o un año
        if month:
            filter_conditions &= Q(fecha_turno__month=month)
        if year:
            filter_conditions &= Q(fecha_turno__year=year)

        # Filtrar turnos completados según las condiciones construidas
        turnos_completados = Turno.objects.filter(filter_conditions)

        # Contar la cantidad de cada servicio en turnos completados
        servicios = Servicio.objects.annotate(
            cantidad_solicitudes=Count('turno', filter=Q(turno__in=turnos_completados))
        ).filter(cantidad_solicitudes__gt=0)  # Solo servicios que han sido solicitados
        
        generado_por = self.usuario_genero_pdf_servicios(request) # Se agrego la nueva funcion para ver que usuario genero el pdf

        context = {
            'servicios': servicios,
            'months': months,
            'years': years,
            'generado_por': generado_por,  # Asegúrarse de que esto esté presente para el contexto
        }

        return render(request, self.template_name, context)
    
    # Funcion para mostrar quien genero el pdf
    def usuario_genero_pdf_servicios(self, request):
        usuario_id = request.session.get('usuario_id')
        if usuario_id:
            usuario = Usuario.objects.get(id=usuario_id)  # Reemplaza con tu modelo de usuario
            return f"{usuario.nombre} {usuario.apellido}"  # Asegúrate de tener estos campos
        return "Desconocido"

# VISTA DE ELIMINACION MASIVA DE TURNOS (ADMINISTRADOR, PELUQUERO)
class EliminarTurnosMasivosView(View):
    def post(self, request):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))

        # Verificar el rol del usuario
        user_role = request.session.get('rol')
        if user_role not in ['Administrador', 'Peluquero']:
            return redirect(reverse_lazy('acceso-no-autorizado'))

        # Obtener los IDs de los turnos a eliminar
        turno_ids = request.POST.getlist('turno_ids')  # Asegúrate de que esto coincida

        # Filtrar los turnos que pueden ser cancelados, excluyendo los completados
        turnos_a_cancelar = Turno.objects.filter(id__in=turno_ids).exclude(estado_turno='completado')

        # Obtener el usuario que está cancelando el turno
        usuario_id = request.session.get('usuario_id')  # Obtener el ID del usuario de la sesión
        if usuario_id:
            usuario_actual = get_object_or_404(Usuario, id=usuario_id)  # Obtener el objeto Usuario

            # Iterar sobre los turnos y actualizar el estado y los campos adicionales
            for turno in turnos_a_cancelar:
                turno.estado_turno = 'cancelado'
                turno.usuario_cambio_estado = usuario_actual  # Asignar el usuario que cambió el estado
                turno.fecha_cambio_estado = timezone.now()  # Establecer la fecha y hora actuales
                turno.save()  # Guardar los cambios en la base de datos
        
                # Enviar correo si el turno ha sido cancelado
                if turno.estado_turno in ['cancelado']:
                    self.enviar_correo(turno)
        
        # Redirigir con un parámetro de éxito
        return redirect(reverse_lazy('ver-turnos') + '?successCancelTurns')
    
    def enviar_correo(self, turno):
        # Activar el idioma español para el contexto
        activate('es')  # Asegura que el idioma sea español en este contexto
        
        # Configurar la localización de Python para que use español
        locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')  # Esto asegura que 'strftime' devuelva los meses en español
        
        cliente_email = turno.usuario.email
        cliente_nombre = turno.usuario.nombre
        peluquero_nombre = turno.peluquero.nombre  # Asumiendo que 'peluquero' es una FK de Turno
        
        # Formatear la fecha del turno en el formato deseado (día, mes, año)
        fecha_formateada = turno.fecha_turno.strftime('%d de %B de %Y')
        
        if turno.estado_turno == 'cancelado':
            # Detalles de los servicios
            servicios = ", ".join([servicio.nombre_servicio for servicio in turno.servicios.all()])

            # Crear el mensaje con más detalles
            subject = "Tu turno ha sido cancelado"
            message = f"""
            Estimado/a {cliente_nombre},

            Tu turno para el {fecha_formateada}, a las {turno.hora_turno} hs. Ha sido cancelado.

            Detalles de tu Turno:
            - Fecha del Turno: {fecha_formateada}
            - Hora del Turno: {turno.hora_turno} hs
            - Servicios Seleccionados: {servicios}
            - Peluquero Asignado: {peluquero_nombre}
            - Precio Total: ${turno.precio_total}

            ¡Saludos cordiales!
            
             Tony Estilista
            """
        
        send_mail(
            subject,
            message,
            None,  # Este campo se omite para que use DEFAULT_FROM_EMAIL (Correo del remitente)
            [cliente_email],  # Correo del cliente
            fail_silently=False,
        )


 #------------------------------------------------VISTA DE USUARIOS CLIENTES-----------------------------------------------------------------------------------#   

# VISTA DE VER MIS TURNOS PARA CADA CLIENTE (CLIENTE)
class VerMisTurnosViews(TemplateView):
    template_name = 'turnos/ver-mis-turnos.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            # Redirigir al login si no está autenticado
            return redirect(reverse_lazy('login'))
        
        # Verificar el rol del usuario
        user_role = request.session.get('rol')
        if user_role not in ['Cliente']:  # Puedes ajustar esto si el rol debe ser algo diferente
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
        # Obtiene el nombre de usuario desde la sesión
        usuario_nombre = request.session.get('nombre_usuario')
        
        # Recuperar el usuario logueado usando el nombre de usuario de la sesión
        usuario = Usuario.objects.get(nombre_usuario=usuario_nombre)
        
        # Filtrar los turnos asociados al usuario logueado
        turnos = Turno.objects.filter(usuario=usuario)
        
        # Obtener el contexto con la lógica definida en get_context_data
        context = self.get_context_data()
        context['turnos'] = turnos
        
        # Renderizar la plantilla con el contexto
        return render(request, self.template_name, context)
    

# VISTA ALTA DE MI TURNO PARA CADA CLIENTE (CLIENTE)
class AltaMiTurnoView(TemplateView):
    template_name = 'turnos/alta-mi-turno.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))
        
        # Verificar el rol del usuario
        user_role = request.session.get('rol')
        if user_role not in ['Cliente']:
            return redirect(reverse_lazy('acceso-no-autorizado'))
        
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_name'] = self.request.session.get('nombre_usuario')
        context['user_role'] = self.request.session.get('rol')
        return context
    
    def get(self, request, *args, **kwargs):
        form = AltaMiTurnoForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request, *args, **kwargs):
        form = AltaMiTurnoForm(request.POST)
        
        # Verificación si el formulario es válido
        if form.is_valid():
            # Obtener datos del formulario
            fecha_turno = form.cleaned_data.get('fecha_turno')
            hora_turno = form.cleaned_data.get('hora_turno')
            usuario_id = request.session['usuario_id']  # Obtener el ID del usuario de la sesión
            
            # Verificar si ya tiene un turno en la misma fecha y hora
            turno_existente = Turno.objects.filter(
                usuario_id=usuario_id,
                fecha_turno=fecha_turno,
                hora_turno=hora_turno,
                estado_turno__in=['pendiente', 'aprobado']  # Validar solo los turnos en estos estados
            ).exists()

            if turno_existente:
                # Si ya existe un turno para la misma fecha y hora, redirigir con un mensaje de error
                return redirect(reverse_lazy('alta-mi-turno') + '?errorShiftExist')
            
            # Si no existe un turno para la misma fecha y hora, continuar y guardar el turno
            turno = form.save(commit=False)
            turno.usuario_id = usuario_id  # Asignar el usuario actual al turno
            
            # Calcular el precio total basado en los servicios seleccionados
            servicios = form.cleaned_data.get('servicios', [])
            turno.precio_total = sum(servicio.precio_servicio for servicio in servicios)
            
            turno.estado_turno = 'pendiente'  # Asignar el estado del turno
            turno.save()  # Guardar el turno en la base de datos

            # Guardar la relación con los servicios seleccionados
            form.save_m2m()  # Esto guarda la relación de ManyToMany
            
            # Enviar correo al administrador o Peluquero notificando sobre el nuevo turno
            self.enviar_correo_empleado(turno)

            # Redirigir después de la creación exitosa del turno
            return redirect(reverse_lazy('ver-mis-turnos') + '?successLoudMyShift')
        
        # Si el formulario no es válido, retorna el mismo formulario con errores
        return render(request, self.template_name, {'form': form})
    
    def enviar_correo_empleado(self, turno):
        # Activar el idioma español para el contexto
        activate('es')  # Asegura que el idioma sea español en este contexto
        
        # Configurar la localización de Python para que use español
        locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')  # Esto asegura que 'strftime' devuelva los meses en español
        
        # Obtener el peluquero asignado al turno
        peluquero = turno.peluquero  # Esto asume que el turno tiene un campo 'peluquero' (FK a Usuario o Peluquero)
        
        # Formatear la fecha del turno en el formato deseado (día, mes, año)
        fecha_formateada = turno.fecha_turno.strftime('%d de %B de %Y')
        
        if peluquero:
            empleado_email = peluquero.email  # Correo del peluquero asignado
            empleado_nombre = peluquero.nombre  # Nombre del peluquero
            
        # Asunto del correo
        subject = f" Tienes un nuevo turno pendiente asignado a ti"

        # Cuerpo del correo
        message = f"""
        Hola {empleado_nombre},

        El cliente {turno.usuario.nombre} ha solicitado un turno con los siguientes detalles:
        - Fecha: {fecha_formateada}
        - Hora: {turno.hora_turno} hs
        - Servicios seleccionados: {', '.join([servicio.nombre_servicio for servicio in turno.servicios.all()])}
        - Precio Total: ${turno.precio_total}

        El estado del turno es pendiente.

        ¡Saludos Cordiales!
        """

        # Enviar correo
        send_mail(
            subject,
            message,
            None,  # Este campo se omite para que use DEFAULT_FROM_EMAIL (Correo del remitente)
            [empleado_email],  # Correo del peluquero o administrador
            fail_silently=False,
        )


# VISTA EDICION DE MI TURNO PARA CADA CLIENTE (CLIENTE)
class EditarMiTurnoView(TemplateView):
    template_name = 'turnos/editar-mi-turno.html'  # Asegúrate de actualizar esto con la ruta a tu template

    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))

        # Verificar que el usuario sea un cliente o un peluquero o administrador
        user_role = request.session.get('rol')
        if user_role not in ['Cliente']:  # Permitir acceso a Clientes
            return redirect(reverse_lazy('acceso-no-autorizado'))
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_name'] = self.request.session.get('nombre_usuario')
        context['user_role'] = self.request.session.get('rol')
        return context

    def get(self, request, *args, **kwargs):
        turno_id = kwargs.get('pk')
        turno = get_object_or_404(Turno, id=turno_id)  # Manejo de errores
        
        # Verificar que el turno pertenece al usuario autenticado
        if turno.usuario.nombre_usuario != request.session['nombre_usuario']:
            return redirect(reverse_lazy('acceso-no-autorizado'))  # Redirigir si no es el dueño del turno

        # Verificar que el estado del turno no sea Aprobado, Completado o Cancelado
        if turno.estado_turno in ['aprobado', 'completado', 'cancelado']:
            return redirect(reverse_lazy('acceso-no-autorizado-edicion-turno'))  # Redirigir si el turno ya no puede ser editado

        form = EditarMiTurnoForm(instance=turno)  # Prellenar el formulario
        context = self.get_context_data()
        context['form'] = form
        context['turno'] = turno
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        turno_id = kwargs.get('pk')
        turno = get_object_or_404(Turno, id=turno_id)

        # Verificar que el turno pertenece al usuario autenticado
        if turno.usuario.nombre_usuario != request.session['nombre_usuario']:
            return redirect(reverse_lazy('acceso-no-autorizado'))  # Redirigir si no es el dueño del turno

        # Verificar que el estado del turno no sea Aprobado o Completado o Cancelado
        if turno.estado_turno in ['aprobado', 'completado', 'cancelado']:
            return redirect(reverse_lazy('acceso-no-autorizado-edicion-turno'))  # Redirigir si el turno ya no puede ser editado

        form = EditarMiTurnoForm(request.POST, instance=turno)

        if form.is_valid():
            # Obtener datos del formulario
            fecha_turno = form.cleaned_data.get('fecha_turno')
            hora_turno = form.cleaned_data.get('hora_turno')
            usuario_id = request.session['usuario_id']  # Obtener el ID del usuario de la sesión

            # Verificar si ya tiene un turno en la misma fecha y hora, excluyendo el turno actual
            turno_existente = Turno.objects.filter(
                usuario_id=usuario_id,
                fecha_turno=fecha_turno,
                hora_turno=hora_turno,
                estado_turno__in=['pendiente', 'aprobado']  # Validar solo los turnos en estos estados
            ).exclude(id=turno_id).exists()

            if turno_existente:
                # Si ya existe un turno para la misma fecha y hora, redirigir con un parámetro de error
                return redirect(reverse_lazy('editar-mi-turno', kwargs={'pk': turno_id}) + '?errorShiftEditExist')

            # Si no existe un turno para la misma fecha y hora, continuar y guardar los cambios en el turno
            turno = form.save(commit=False)
            turno.usuario_id = usuario_id  # Asegurarse de que el usuario actual esté asignado

            # Calcular el precio total utilizando los precios actualizados de los servicios seleccionados
            servicios = form.cleaned_data.get('servicios', [])
            turno.precio_total = sum(servicio.precio_servicio for servicio in servicios)

            # Guarda los cambios en el turno
            form.save(commit=False)  # Guarda sin hacer commit a la base de datos
            turno.save()  # Guarda el objeto Turno actualizado
            form.save_m2m()  # Guarda las relaciones de ManyToManyField
            
            # Enviar correo al administrador o Peluquero notificando sobre el nuevo turno
            self.enviar_correo_empleado(turno)

            return redirect(reverse_lazy('ver-mis-turnos') + '?successEditMyShift')

        # Si el formulario no es válido, volver a renderizar con los errores
        context = self.get_context_data()
        context['form'] = form
        context['turno'] = turno
        return render(request, self.template_name, context)
    
    def enviar_correo_empleado(self, turno):
        # Activar el idioma español para el contexto
        activate('es')  # Asegura que el idioma sea español en este contexto
        
        # Configurar la localización de Python para que use español
        locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')  # Esto asegura que 'strftime' devuelva los meses en español
        
        # Obtener el peluquero asignado al turno
        peluquero = turno.peluquero  # Esto asume que el turno tiene un campo 'peluquero' (FK a Usuario o Peluquero)
        
        # Formatear la fecha del turno en el formato deseado (día, mes, año)
        fecha_formateada = turno.fecha_turno.strftime('%d de %B de %Y')
        
        if peluquero:
            empleado_email = peluquero.email  # Correo del peluquero asignado
            empleado_nombre = peluquero.nombre  # Nombre del peluquero
            
        # Asunto del correo
        subject = f"Se ha actualizado un turno para ti"

        # Cuerpo del correo
        message = f"""
        Hola {empleado_nombre},

        El cliente {turno.usuario.nombre} ha actualizado un turno con los siguientes detalles:
        - Fecha del Turno: {fecha_formateada}
        - Hora del Turno: {turno.hora_turno} hs
        - Servicios Seleccionados: {', '.join([servicio.nombre_servicio for servicio in turno.servicios.all()])}
        - Precio Total: ${turno.precio_total}

        El estado del turno es pendiente.

        ¡Saludos Cordiales!
        """

        # Enviar correo
        send_mail(
            subject,
            message,
            None,  # Este campo se omite para que use DEFAULT_FROM_EMAIL (Correo del remitente)
            [empleado_email],  # Correo del peluquero o administrador
            fail_silently=False,
        )


# VISTA ELIMINACION DE MI TURNO PARA CADA CLIENTE (CLIENTE)
class BorrarMiTurnoView(View):
    def post(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))
        
        # Verificar el rol del usuario
        user_role = request.session.get('rol')
        if user_role not in ['Cliente']:  # Solo los administradores pueden eliminar turnos
            return redirect(reverse_lazy('acceso-no-autorizado'))
        
        turno_id = kwargs.get('pk')  # Obtener el id del turno desde la URL
        turno = get_object_or_404(Turno, id=turno_id)  # Obtiene el turno o muestra un 404 si no existe
        
        # Verificar que el turno pertenece al usuario autenticado
        if turno.usuario.nombre_usuario != request.session['nombre_usuario']:
            return redirect(reverse_lazy('acceso-no-autorizado'))  # Redirigir si no es el dueño del turno
        
        # Verificar que el estado del turno Completado
        if turno.estado_turno in ['completado', 'cancelado']:
            return redirect(reverse_lazy('acceso-no-autorizado-eliminacion-turno'))  # Redirigir si el turno ya no puede ser editado
        
        # Cambiar el estado a 'Cancelado' en lugar de eliminar el turno
        turno.estado_turno = 'cancelado'
        
        # Obtener el usuario que está cancelando el turno
        usuario_id = request.session.get('usuario_id')  # Obtener el ID del usuario de la sesión
        if usuario_id:
            usuario_actual = get_object_or_404(Usuario, id=usuario_id)  # Obtener el objeto Usuario
            turno.usuario_cambio_estado = usuario_actual  # Asignar el usuario que cambió el estado
            turno.fecha_cambio_estado = timezone.now() # Establecer la fecha y hora actuales
        
        turno.save()
        
        # Enviar correo al peluquero notificando sobre la cancelación
        self.enviar_correo_cancelacion(turno)
        
        # messages.success(request, 'El turno ha sido eliminado exitosamente.')
        return redirect(reverse_lazy('ver-mis-turnos') + '?successDeleteMyShift')  # Redirigir después de la eliminación
    
    def enviar_correo_cancelacion(self, turno):
        # Activar el idioma español para el contexto
        activate('es')  # Asegura que el idioma sea español en este contexto
        
        # Configurar la localización de Python para que use español
        locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')  # Esto asegura que 'strftime' devuelva los meses en español

        # Obtener el peluquero asignado al turno
        peluquero = turno.peluquero  # Esto asume que el turno tiene un campo 'peluquero' (FK a Usuario o Peluquero)
        
        # Formatear la fecha del turno en el formato deseado (día, mes, año)
        fecha_formateada = turno.fecha_turno.strftime('%d de %B de %Y')
        
        if peluquero:
            empleado_email = peluquero.email  # Correo del peluquero asignado
            empleado_nombre = peluquero.nombre  # Nombre del peluquero

        # Convertir la fecha de cambio de estado a la zona horaria local
        fecha_cambio_local = timezone.localtime(turno.fecha_cambio_estado)
        
        # Formatear la fecha de cambio de estado en el formato deseado
        date_format = DateFormat(fecha_cambio_local)
        fecha_cambio_formateada = date_format.format("j \d\e F H:i")  # Formato
        
        # Asunto del correo
        subject = f"Turno cancelado"

        # Cuerpo del correo
        message = f"""
        Hola {empleado_nombre},

        El cliente {turno.usuario.nombre_usuario} ha cancelado su turno con los siguientes detalles:
        - Fecha del Turno: {fecha_formateada}
        - Hora del Turno: {turno.hora_turno} hs
        - Servicios Seleccionados: {', '.join([servicio.nombre_servicio for servicio in turno.servicios.all()])}
        - Precio Total: ${turno.precio_total}

        El estado del turno ha sido cambiado a 'Cancelado' por el usuario {turno.usuario.nombre_usuario} en la fecha y hora {fecha_cambio_formateada}.

        ¡Saludos Cordiales!
        """

        # Enviar correo
        send_mail(
            subject,
            message,
            None,  # Este campo se omite para que use DEFAULT_FROM_EMAIL (Correo del remitente)
            [empleado_email],  # Correo del peluquero o administrador
            fail_silently=False,
    )
    
# VISTA DE MANUAL DE USUARIO PARA TURNOS (CLIENTE)
class ManualUsuarioTurnoView(TemplateView):
    template_name = 'turnos/manual-usuario-turno.html'  # Asegúrate de actualizar esto con la ruta a tu template
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))

        # Verificar que el usuario sea un cliente
        user_role = request.session.get('rol')
        if user_role not in ['Cliente']:  # Permitir acceso a Clientes
            return redirect(reverse_lazy('acceso-no-autorizado'))
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_name'] = self.request.session.get('nombre_usuario')
        context['user_role'] = self.request.session.get('rol')
        return context

# VISTA PARA FILTRAR PELUQUEROS SIN TURNOS EXISTENTES (CLIENTE)
class FiltrarPeluquerosView(View):
    def get(self, request):
        fecha_turno = request.GET.get('fecha_turno')
        hora_turno = request.GET.get('hora_turno')
        
        if not fecha_turno or not hora_turno:
            return JsonResponse({'error': 'Faltan parámetros de fecha o hora'}, status=400)

        # Buscar los turnos existentes en la fecha y hora seleccionadas
        turnos_existentes = Turno.objects.filter(
            fecha_turno=fecha_turno, 
            hora_turno=hora_turno,
            estado_turno__in=['aprobado', 'pendiente']
        )

        # Obtener los peluqueros ocupados (que ya tienen turno en esa fecha y hora)
        peluqueros_ocupados = [turno.peluquero.id for turno in turnos_existentes]

        # Obtener los peluqueros disponibles (sin turnos ocupados en esa fecha y hora)
        peluqueros_disponibles = Usuario.objects.filter(
            rol__in=['Administrador', 'Peluquero'], 
            es_activo=True
        ).exclude(id__in=peluqueros_ocupados)

        # Filtrar también por peluqueros cuya fecha_disponible no coincida con la fecha seleccionada
        peluqueros_disponibles = peluqueros_disponibles.filter(
            Q(fecha_disponible__isnull=True) | ~Q(fecha_disponible=fecha_turno)
        )

        # Crear la respuesta con los peluqueros disponibles y los turnos ocupados
        peluqueros_data = [{'id': peluquero.id, 'nombre': peluquero.nombre_usuario, 'fecha_disponible': peluquero.fecha_disponible} for peluquero in peluqueros_disponibles]
        
        return JsonResponse({'peluqueros': peluqueros_data, 'turnosExistentes': [turno.id for turno in turnos_existentes]})

    