# usuarios/admin.py
from django.contrib import admin
from .models import Usuario

class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('nombre_usuario', 'nombre', 'apellido', 'genero', 'rol', 'es_activo', 'email', 'telefono')
    search_fields = ('nombre_usuario', 'nombre', 'apellido', 'email')
    list_filter = ('genero', 'rol', 'es_activo')

admin.site.register(Usuario, UsuarioAdmin)