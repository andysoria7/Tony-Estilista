from django.contrib import admin
from .models import Turno

# Register your models here.

class TurnoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'fecha_turno', 'hora_turno', 'estado_turno', 'get_servicios')  # Campos a mostrar en la lista
    list_filter = ('estado_turno', 'fecha_turno')  # Filtros laterales en el panel de administración
    search_fields = ('usuario__nombre_usuario', 'fecha_turno', 'hora_turno')  # Campos por los que se puede buscar
    date_hierarchy = 'fecha_turno'  # Permite filtrar por fecha en una vista jerárquica

admin.site.register(Turno, TurnoAdmin)