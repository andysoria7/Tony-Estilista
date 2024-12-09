
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import TemplateView
from .models import Servicio
from .forms import AltaServicioForm, EditarServicioForm
from django.views import View

# Create your views here.

# VISTA DE VER SERVICIOS (ADMINISTRADOR, PELUQUERO)
class VerServiciosView(TemplateView):
    template_name = 'servicios/ver-servicios.html'
    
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
        servicios = Servicio.objects.all()  # Obtiene todos los servicios
        context = self.get_context_data()
        context['servicios'] = servicios
        return render(request, self.template_name, context)

# VISTA DE ALTA DE SERVICIO (ADMINISTRADOR)
class AltaServicioView(TemplateView):
    template_name = 'servicios/alta-servicio.html'
    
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
        form = AltaServicioForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request, *args, **kwargs):
        form = AltaServicioForm(request.POST)
        if form.is_valid():
            form.save()
            # messages.success(request, 'El servicio se ha dado de alta exitosamente.')
            return redirect(reverse_lazy('ver-servicios') + '?successLoudService')  # Redirigir al ver servicios después de la alta exitosa
        return render(request, self.template_name, {'form': form})


# VISTA DE EDICION DE SERVICIO (ADMINISTRADOR)
class EditServicioView(TemplateView):
    template_name = 'servicios/editar-servicio.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'nombre_usuario' not in request.session:
            return redirect(reverse_lazy('login'))

        # Verificar el rol del usuario
        user_role = request.session.get('rol')
        if user_role not in ['Administrador']:  # Solo los administradores pueden editar servicios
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
        servicio_id = kwargs.get('pk')  # Obtener el id del servicio desde la URL
        servicio = Servicio.objects.get(id=servicio_id)  # Obtener el servicio correspondiente
        
        form =EditarServicioForm(instance=servicio)  # Prellenar el formulario con los datos del servicio a editar
        context = self.get_context_data()
        context['form'] = form
        context['servicio'] = servicio
        return render(request, self.template_name, context)
    
    def post(self, request, *args, **kwargs):
        servicio_id = kwargs.get('pk')
        servicio = Servicio.objects.get(id=servicio_id)
        
        form = EditarServicioForm(request.POST, instance=servicio)  # Pasa el formulario con los datos existentes

        if form.is_valid():
            form.save()  # Guarda los cambios en el servicio
            # messages.success(request, 'El servicio ha sido actualizado exitosamente.')
            return redirect(reverse_lazy('ver-servicios') + '?successEditService')  # Redirigir después de la edición exitosa
        
        context = self.get_context_data()
        context['form'] = form
        return render(request, self.template_name, context)