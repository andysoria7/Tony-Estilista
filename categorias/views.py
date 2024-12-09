from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import TemplateView
from .models import Categoria
from django.views import View
from .forms import AltaCategoriaForm, EditarCategoriaForm

# Create your views here.

# VISTA DE VER CATEGORIAS (ADMINISTRADOR, PELUQUERO)
class VerCategoriasView(TemplateView):
    template_name = 'categorias/ver-categorias.html'
    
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
        categorias = Categoria.objects.all()  # Obtiene todas las categorias
        context = self.get_context_data()
        context['categorias'] = categorias
        return render(request, self.template_name, context)

# VISTA DE ALTA DE CATEGORIA (ADMINISTRADOR)
class AltaCategoriaView(TemplateView):
    template_name = 'categorias/alta-categoria.html'
    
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
        form = AltaCategoriaForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request, *args, **kwargs):
        form = AltaCategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            # messages.success(request, 'La categoria se ha dado de alta exitosamente.')
            return redirect(reverse_lazy('ver-categorias') + '?successLoudCategory')  # Redirigir al ver categorias después de la alta exitosa
        return render(request, self.template_name, {'form': form})

# VISTA DE EDICION DE CATEGORIA (ADMINISTRADOR)
class EditCategoriaView(TemplateView):
    template_name = 'categorias/editar-categoria.html'
    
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
        categoria_id = kwargs.get('pk')  # Obtener el id de la categoria desde la URL
        categoria = Categoria.objects.get(id=categoria_id)  # Obtener la categoria correspondiente
        
        form = EditarCategoriaForm(instance=categoria)  # Prellenar el formulario con los datos de la categoria a editar
        context = self.get_context_data()
        context['form'] = form
        context['categoria'] = categoria
        return render(request, self.template_name, context)
    
    def post(self, request, *args, **kwargs):
        categoria_id = kwargs.get('pk')
        categoria = Categoria.objects.get(id=categoria_id)
        
        form = EditarCategoriaForm(request.POST, instance=categoria)  # Pasa el formulario con los datos existentes

        if form.is_valid():
            form.save()  # Guarda los cambios en la categoria
            # messages.success(request, 'La categoria ha sido actualizado exitosamente.')
            return redirect(reverse_lazy('ver-categorias') + '?successEditCategory')  # Redirigir después de la edición exitosa
        
        context = self.get_context_data()
        context['form'] = form
        return render(request, self.template_name, context)