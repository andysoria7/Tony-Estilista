from django.db import models
from categorias.models import Categoria

class Servicio(models.Model):
    nombre_servicio = models.CharField(max_length=100)
    precio_servicio = models.PositiveIntegerField(help_text="Precio del servicio en unidades monetarias.")
    tiempo_servicio = models.PositiveIntegerField(help_text="Tiempo estimado en minutos para completar el servicio.")
    es_paralelo = models.BooleanField(default=False, help_text="Indica si el servicio se puede realizar en paralelo con otros.")
    
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, related_name='servicios')
    
    # Nuevo campo para registrar si el servicio está activo
    activo_servicio = models.BooleanField(default=True, help_text="Indica si el servicio está activo.")

    def __str__(self):
        return self.nombre_servicio