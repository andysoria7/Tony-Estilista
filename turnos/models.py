from django.db import models
from servicios.models import Servicio
from usuarios.models import Usuario
from datetime import date

# Create your models here.

class Turno(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='turnos')
    peluquero = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='turnos_peluquero', limit_choices_to={'rol__in': ['Administrador', 'Peluquero']})
    servicios = models.ManyToManyField(Servicio)
    fecha_turno = models.DateField(default=date.today)
    hora_turno = models.CharField(max_length=5, help_text="Hora del turno en formato HH:MM")
    estado_turno = models.CharField(max_length=50, choices=[('pendiente', 'Pendiente'), ('aprobado', 'Aprobado'), ('completado', 'Completado'), ('cancelado', 'Cancelado')]) # Estado pendiente por defecto

    # Nuevo campo
    precio_total = models.PositiveIntegerField(default=0, help_text="Precio total del servicio en el momento de la creación del turno.")
    
    # Nuevos campos
    usuario_cambio_estado = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, related_name='turnos_cambiados')
    fecha_cambio_estado = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Turno de {self.usuario.nombre_usuario} para {self.fecha_turno}"
    
    def get_servicios(self):
        return ", ".join([servicio.nombre_servicio for servicio in self.servicios.all()])
    get_servicios.short_description = 'Servicios'