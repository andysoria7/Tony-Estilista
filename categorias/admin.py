# categorias/admin.py
from django.contrib import admin
from .models import Categoria

class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre_categoria', 'descripcion_categoria')
    search_fields = ('nombre_categoria', 'descripcion_categoria')
    list_filter = ('nombre_categoria', 'descripcion_categoria')

admin.site.register(Categoria, CategoriaAdmin)