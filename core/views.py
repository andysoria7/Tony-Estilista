# core/views.py
from django.shortcuts import render
from django.views.generic import TemplateView

class HomeView(TemplateView):
    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context

# PAGINA DE NUESTROS SERVICIOS
class OurServicesView(TemplateView):
    template_name = 'core/our-services.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context

# PAGINA DE SOBRE NOSOTROS
class AboutUsView(TemplateView):
    template_name = 'core/about-us.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context

# PAGINA DE PREGUNTAS FRECUENTES
class FaqFrecuencyView(TemplateView):
    template_name = 'core/faq-frecuency.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Accede a los datos del usuario desde la sesión
        if 'nombre_usuario' in self.request.session:
            context['user_name'] = self.request.session['nombre_usuario']
            context['user_role'] = self.request.session.get('rol')
        return context