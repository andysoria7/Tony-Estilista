from django.contrib import admin
from .models import Servicio

# Clase personalizada para la administración del modelo Servicio
class ServicioAdmin(admin.ModelAdmin):
    # Campos que se mostrarán en la lista del admin
    list_display = ('nombre_servicio', 'precio_servicio', 'tiempo_servicio', 'es_paralelo', 'categoria')
    
    # Campos que se podrán buscar desde el admin
    search_fields = ('nombre_servicio', 'categoria__nombre_categoria')  # Busca por nombre del servicio y nombre de la categoría
    
    # Campos por los que se podrá filtrar
    list_filter = ('es_paralelo', 'categoria')  # Filtrar por si el servicio es paralelo y por categoría
    
    # Campos que aparecerán como editables en línea en el listado del admin
    list_editable = ('precio_servicio', 'tiempo_servicio', 'es_paralelo')  # Editables directamente desde la lista de servicios

# Registro del modelo Servicio con la clase personalizada
admin.site.register(Servicio, ServicioAdmin)