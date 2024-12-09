from django.db import models
from django.contrib.auth.hashers import make_password, check_password

class Usuario(models.Model):
    GENERO_CHOICES = (
        ('Masculino', 'Masculino'),
        ('Femenino', 'Femenino'),
    )
    ROL_CHOICES = (
        ('Administrador', 'Administrador'),
        ('Peluquero', 'Peluquero'),
        ('Cliente', 'Cliente'),
    )

    nombre = models.CharField(max_length=30)
    apellido = models.CharField(max_length=30)
    dni = models.PositiveIntegerField(unique=True)
    fecha_nacimiento = models.DateField()
    nombre_usuario = models.CharField(max_length=30, unique=True)
    email = models.EmailField(unique=True)
    genero = models.CharField(max_length=15, choices=GENERO_CHOICES, default='Masculino')
    telefono = models.CharField(max_length=15) # Valor por defecto para registros existentes.
    contrasenia = models.CharField(max_length=128)  # Sin blank=True  # Guardar encriptado
    rol = models.CharField(max_length=13, choices=ROL_CHOICES)
    es_activo = models.BooleanField(default=True)
    
    token = models.CharField(max_length=255, blank=True, null=True)  # Campo para el token
    
    # Nuevos campos para geolocalización
    latitud = models.FloatField(null=True, blank=True)
    longitud = models.FloatField(null=True, blank=True)
    
    # Cambiar disponible por fecha
    fecha_disponible = models.DateField(null=True, blank=True)  # Fecha en la que NO estará disponible

    def set_password(self, raw_password):
        self.contrasenia = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.contrasenia)

    def save(self, *args, **kwargs):
        # Encriptar la contraseña solo si se ha proporcionado una nueva
        if 'contrasenia' in self.__dict__ and self.contrasenia and not self.contrasenia.startswith('pbkdf2_sha256$'):
            self.set_password(self.contrasenia)
        super(Usuario, self).save(*args, **kwargs)

    def __str__(self):
        return self.nombre_usuario