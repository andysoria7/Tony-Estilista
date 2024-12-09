# usuarios/forms.py
from django import forms
from django.core.exceptions import ValidationError
from .models import Usuario
import re
import uuid
from datetime import date, timedelta
from captcha.fields import CaptchaField  # Importa el campo Captcha

# LOGIN DE USUARIOS
class LoginForm(forms.Form):
    
    # Configuración del campo 'nombre_usuario'
    nombre_usuario = forms.CharField(
        label='Nombre de usuario',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,  # Campo obligatorio
    )
    
    # Configuración del campo 'contrasenia'
    contrasenia = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'type':'password'}),
        required=True,  # Campo obligatorio
    )
    
    def __init__(self, *args, mostrar_captcha=False, **kwargs):
        super(LoginForm, self).__init__(*args, **kwargs)

        # Agregar el campo captcha si es necesario
        if mostrar_captcha:
            self.fields['captcha'] = CaptchaField()
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                field.widget.attrs.update({'class': 'form-control'})

# FORMULARIO DE REGISTRO DE USUARIOS
class RegistroForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['nombre', 'apellido', 'genero', 'nombre_usuario', 'email', 'telefono', 'latitud', 'longitud', 'fecha_nacimiento', 'dni']
    
    # Configuración del campo 'nombre'    
    nombre = forms.CharField(
        label='Nombre',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'apellido' 
    apellido = forms.CharField(
        label='Apellido',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'dni'
    dni = forms.IntegerField(
        label='DNI',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'type': 'number',
        }),
        required=True,
    )
    
    # Configuración del campo 'fecha_nacimiento'
    fecha_nacimiento = forms.DateField(
        label='Fecha de Nacimiento',
        widget=forms.SelectDateWidget(
            years=range(1900, date.today().year + 1),  # Asegúrate de que el año mínimo sea el correcto
            attrs={
                'class': 'form-control'
            }
        ),
        required=True,
    )
    
    # Configuración del campo 'nombre_usuario' 
    nombre_usuario = forms.CharField(
        label='Nombre de usuario',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'email' 
    email = forms.EmailField(
        label='Correo electrónico',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'type':'email'}),
        required=True,
    )
    
    # Configuración del campo 'genero' 
    genero = forms.ChoiceField(
        label='Género',
        choices=Usuario.GENERO_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True,
    )
    
    
    # Configuración del campo 'telefono' 
    telefono = forms.CharField(
        label='Teléfono',
        max_length=15,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'type':'number'}),
        required=True,
    )
    
    # Configuración del campo 'contrasenia' 
    contrasenia = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'type':'password'}),
        required=True,
    )
    
    # Configuración del campo 'confirmar_contrasenia' 
    confirmar_contrasenia = forms.CharField(
        label='Confirmar Contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'type':'password'}),
        required=True,
    )
    
    # Configuración del campo 'latitud' (readonly)
    latitud = forms.FloatField(
        label='Latitud',
        widget=forms.HiddenInput(),
        required=False,
    )

    # Configuración del campo 'longitud' (readonly)
    longitud = forms.FloatField(
        label='Longitud',
        widget=forms.HiddenInput(),
        required=False,
    )

    # Campo Captcha
    captcha = CaptchaField()  # Agrega el campo Captcha
    
    def clean_nombre_usuario(self):
        nombre_usuario = self.cleaned_data.get('nombre_usuario')
        
        # Eliminar espacios en blanco al inicio y al final
        nombre_usuario = nombre_usuario.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not nombre_usuario:
            raise ValidationError('El nombre de usuario no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el nombre de usuario solo contenga letras y números, sin espacios ni símbolos
        if not re.match(r'^[a-zA-Z0-9]+$', nombre_usuario):
            raise ValidationError('El nombre de usuario solo puede contener letras y números, sin espacios ni símbolos.')
                                  
        if Usuario.objects.filter(nombre_usuario=nombre_usuario).exists():
            raise ValidationError('Ya existe un usuario con ese nombre de usuario.')
        return nombre_usuario
    
    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        
        # Eliminar espacios en blanco al inicio y al final
        nombre = nombre.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not nombre:
            raise ValidationError('El nombre no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el nombre solo contenga letras y números, sin espacios ni símbolos
        if not re.match(r'^[a-zA-Z]+$', nombre):
            raise ValidationError('El nombre solo puede contener letras, sin números ni espacios en blanco ni simbolos.') 
        
        return nombre
    
    def clean_apellido(self):
        apellido = self.cleaned_data.get('apellido')
        
        # Eliminar espacios en blanco al inicio y al final
        apellido = apellido.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not apellido:
            raise ValidationError('El apellido no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el apellido solo contenga letras y números, sin espacios ni símbolos
        if not re.match(r'^[a-zA-Z]+$', apellido):
            raise ValidationError('El apellido solo puede contener letras, sin números ni espacios en blanco ni simbolos.') 
        
        return apellido

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Usuario.objects.filter(email=email).exists():
            raise ValidationError('Ya existe un usuario con ese correo electrónico.')
        return email
    
    def clean_dni(self):
        dni = self.cleaned_data.get('dni')

        # Asegúrate de que el DNI sea un número de 8 dígitos
        if dni is not None:
            if len(str(dni)) != 8:
                raise ValidationError('El DNI debe tener exactamente 8 dígitos.')
        
            # Verificación de existencia del DNI en la base de datos
            if Usuario.objects.filter(dni=dni).exists():
                raise ValidationError('Ya existe un usuario con este DNI.')
            
            if dni < 0:
                raise ValidationError('El DNI debe ser un numero entero positivo')
        
        return dni
    
    def clean_fecha_nacimiento(self):
        fecha_nacimiento = self.cleaned_data.get('fecha_nacimiento')
        if fecha_nacimiento:
            # Calcula la fecha límite de nacimiento para ser mayor de 15 años
            fecha_limite = date.today() - timedelta(days=15 * 365.25)  # Aproximación de 15 años

            if fecha_nacimiento > fecha_limite:
                raise ValidationError('Debes tener al menos 15 años para registrarte.')

        return fecha_nacimiento
    
    def clean_telefono(self):
        telefono = self.cleaned_data.get('telefono')
        if not telefono.isdigit():
            raise ValidationError('El teléfono solo puede contener números.')
        return telefono
    
        
    def clean(self):
        cleaned_data = super().clean()
        contrasenia = cleaned_data.get('contrasenia')
        confirmar_contrasenia = cleaned_data.get('confirmar_contrasenia')

        # Validación de longitud mínima de la contraseña
        if contrasenia and len(contrasenia) < 8:
            self.add_error('contrasenia', 'La contraseña es demasiado corta. Debe contener por lo menos 8 caracteres.')

        # Validación de coincidencia de contraseñas
        if contrasenia != confirmar_contrasenia:
            self.add_error('confirmar_contrasenia', 'Las contraseñas no coinciden.')

        return cleaned_data

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.set_password(self.cleaned_data['contrasenia'])
        usuario.rol = 'Cliente'  # Asigna el rol de Cliente por defecto
        usuario.es_activo = False  # El usuario no está activo hasta que active su cuenta
        usuario.token = str(uuid.uuid4())  # Asignar un token único para la activación
        if commit:
            usuario.save()
        return usuario
    
    def __init__(self, *args, **kwargs):
        super(RegistroForm, self).__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                field.widget.attrs.update({'class': 'form-control'})
    
# FORMULARIO PARA CAMBIAR LA CONTRASEÑA
class CambioContrasenaForm(forms.Form):
    
    # Configuración del campo 'contrasenia_actual'
    contrasenia_actual = forms.CharField(
        label='Contraseña actual',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'type':'password'}),
        required=True,
    )
    
    # Configuración del campo 'nueva_contrasenia'
    nueva_contrasenia = forms.CharField(
        label='Nueva contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'type':'password'}),
        required=True,
    )
    
    # Configuración del campo 'confirmar_nueva_contrasenia'
    confirmar_nueva_contrasenia = forms.CharField(
        label='Confirmar nueva contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'type':'password'}),
        required=True,
    )

    def __init__(self, *args, **kwargs):
        self.usuario = kwargs.pop('usuario', None)
        super().__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                field.widget.attrs.update({'class': 'form-control'})

    def clean(self):
        cleaned_data = super().clean()
        contrasenia_actual = cleaned_data.get('contrasenia_actual')
        nueva_contrasenia = cleaned_data.get('nueva_contrasenia')
        confirmar_nueva_contrasenia = cleaned_data.get('confirmar_nueva_contrasenia')

        # Validación de contraseña actual
        if contrasenia_actual:
            if not self.usuario.check_password(contrasenia_actual):
                self.add_error('contrasenia_actual', 'La contraseña actual es incorrecta.')

        # Validación de longitud mínima de la nueva contraseña
        if nueva_contrasenia and len(nueva_contrasenia) < 8:
            self.add_error('nueva_contrasenia', 'La nueva contraseña es demasiado corta. Debe contener por lo menos 8 caracteres.')

        # Validación de coincidencia de contraseñas
        if nueva_contrasenia != confirmar_nueva_contrasenia:
            self.add_error('confirmar_nueva_contrasenia', 'Las nuevas contraseñas no coinciden.')

        return cleaned_data

# FORMULARIO DE ALTA DE USUARIO (ADMINISTRADOR)
class AltaUsuarioForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['nombre', 'apellido', 'genero', 'nombre_usuario', 'email', 'telefono', 'rol', 'es_activo', 'latitud', 'longitud', 'fecha_nacimiento', 'dni']
    
    # Configuración del campo 'nombre'    
    nombre = forms.CharField(
        label='Nombre',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'apellido'
    apellido = forms.CharField(
        label='Apellido',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuracion del campo 'dni'
    dni = forms.IntegerField(
        label='DNI',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'type': 'number',
        }),
        required=True,
    )
    
    # Configuración del campo 'fecha_nacimiento'
    fecha_nacimiento = forms.DateField(
        label='Fecha de Nacimiento',
        widget=forms.SelectDateWidget(
            years=range(1900, date.today().year + 1),  # Asegúrate de que el año mínimo sea el correcto
            attrs={
                'class': 'form-control'
            }
        ),
        required=True,
    )
    
    # Configuración del campo 'nombre_usuario'
    nombre_usuario = forms.CharField(
        label='Nombre de usuario',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'email'
    email = forms.EmailField(
        label='Correo electrónico',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'type':'email'}),
        required=True,
    )
    
    # Configuración del campo 'genero'
    genero = forms.ChoiceField(
        label='Género',
        choices=Usuario.GENERO_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True,
    )
    
    # Configuración del campo 'telefono'
    telefono = forms.CharField(
        label='Teléfono',
        max_length=15,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'type':'number'}),
        required=True,
    )
    
    # Configuración del campo 'contrasenia'
    contrasenia = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'type':'password'}),
        required=True,
    )
    
    # Configuración del campo 'confirmar_contrasenia'
    confirmar_contrasenia = forms.CharField(
        label='Confirmar Contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'type':'password'}),
        required=True,
    )
    
    # Configuración del campo 'rol'
    rol = forms.ChoiceField(
        label='Rol',
        choices=Usuario.ROL_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True,
    )
    
    # Configuración del campo 'es_activo'
    es_activo = forms.BooleanField(
        label='Activo',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )
    
    latitud = forms.FloatField(
        label='Latitud',
        widget=forms.HiddenInput(),
        required=False,
    )

    longitud = forms.FloatField(
        label='Longitud',
        widget=forms.HiddenInput(),
        required=False,
    )

    def clean_nombre_usuario(self):
        nombre_usuario = self.cleaned_data.get('nombre_usuario')
        
        # Eliminar espacios en blanco al inicio y al final
        nombre_usuario = nombre_usuario.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not nombre_usuario:
            raise ValidationError('El nombre de usuario no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el nombre de usuario solo contenga letras y números, sin espacios ni símbolos
        if not re.match(r'^[a-zA-Z0-9]+$', nombre_usuario):
            raise ValidationError('El nombre de usuario solo puede contener letras y números, sin espacios ni símbolos.')
        
        if Usuario.objects.filter(nombre_usuario=nombre_usuario).exists():
            raise ValidationError('Ya existe un usuario con ese nombre de usuario.')
        return nombre_usuario
    
    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        
        # Eliminar espacios en blanco al inicio y al final
        nombre = nombre.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not nombre:
            raise ValidationError('El nombre no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el nombre solo contenga letras y números, sin espacios ni símbolos
        if not re.match(r'^[a-zA-Z]+$', nombre):
            raise ValidationError('El nombre solo puede contener letras, sin números ni espacios en blanco ni simbolos.') 
        
        return nombre
    
    def clean_apellido(self):
        apellido = self.cleaned_data.get('apellido')
        
        # Eliminar espacios en blanco al inicio y al final
        apellido = apellido.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not apellido:
            raise ValidationError('El apellido no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el apellido solo contenga letras y números, sin espacios ni símbolos
        if not re.match(r'^[a-zA-Z]+$', apellido):
            raise ValidationError('El apellido solo puede contener letras, sin números ni espacios en blanco ni simbolos.') 
        
        return apellido

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Usuario.objects.filter(email=email).exists():
            raise ValidationError('Ya existe un usuario con ese correo electrónico.')
        return email
    
    def clean_dni(self):
        dni = self.cleaned_data.get('dni')

        # Asegúrate de que el DNI sea un número de 8 dígitos
        if dni is not None:
            if len(str(dni)) != 8:
                raise ValidationError('El DNI debe tener exactamente 8 dígitos.')
        
            # Verificación de existencia del DNI en la base de datos
            if Usuario.objects.filter(dni=dni).exists():
                raise ValidationError('Ya existe un usuario con este DNI.')
            
            if dni < 0:
                raise ValidationError('El DNI debe ser un numero entero positivo')
        
        return dni
    
    def clean_fecha_nacimiento(self):
        fecha_nacimiento = self.cleaned_data.get('fecha_nacimiento')
        if fecha_nacimiento:
            # Calcula la fecha límite de nacimiento para ser mayor de 15 años
            fecha_limite = date.today() - timedelta(days=15 * 365.25)  # Aproximación de 15 años

            if fecha_nacimiento > fecha_limite:
                raise ValidationError('Debes tener al menos 15 años para registrarte.')

        return fecha_nacimiento
    
    def clean_telefono(self):
        telefono = self.cleaned_data.get('telefono')
        if not telefono.isdigit():
            raise ValidationError('El teléfono solo puede contener números.')
        return telefono
    

    def clean(self):
        cleaned_data = super().clean()
        contrasenia = cleaned_data.get('contrasenia')
        confirmar_contrasenia = cleaned_data.get('confirmar_contrasenia')

        # Validación de longitud mínima de la contraseña
        if contrasenia and len(contrasenia) < 8:
            self.add_error('contrasenia', 'La contraseña es demasiado corta. Debe contener por lo menos 8 caracteres.')

        # Validación de coincidencia de contraseñas
        if contrasenia != confirmar_contrasenia:
            self.add_error('confirmar_contrasenia', 'Las contraseñas no coinciden.')

        return cleaned_data

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.set_password(self.cleaned_data['contrasenia'])
        if 'es_activo' in self.cleaned_data:
            usuario.es_activo = self.cleaned_data['es_activo']
        if commit:
            usuario.save()
        return usuario
    
    def __init__(self, *args, **kwargs):
        super(AltaUsuarioForm, self).__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                # Evitamos aplicar 'form-control' a tipos de campo que no lo requieren
                if not isinstance(field.widget, forms.CheckboxInput):
                    field.widget.attrs.update({'class': 'form-control'})

# FORMULARIO DE EDICIÓN DE USUARIO (ADMINISTRADOR)
class EdicionUsuarioForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['nombre', 'apellido', 'genero', 'email', 'telefono', 'rol', 'es_activo', 'latitud', 'longitud', 'fecha_nacimiento', 'dni']
    
    # Configuración del campo 'nombre'    
    nombre = forms.CharField(
        label='Nombre',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'apellido'
    apellido = forms.CharField(
        label='Apellido',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'dni'
    dni = forms.IntegerField(
        label='DNI',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'type': 'number',
        }),
        required=True,
    )
    
    # Configuración del campo 'fecha_nacimiento'
    fecha_nacimiento = forms.DateField(
        label='Fecha de Nacimiento',
        widget=forms.SelectDateWidget(
            years=range(1900, date.today().year + 1),  # Asegúrate de que el año mínimo sea el correcto
            attrs={
                'class': 'form-control'
            }
        ),
        required=True,
    )
    
    # Configuración del campo 'email'
    email = forms.EmailField(
        label='Correo electrónico',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'type':'email'}),
        required=True,
    )
    
    # Configuración del campo 'genero'
    genero = forms.ChoiceField(
        label='Género',
        choices=Usuario.GENERO_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True,
    )
    
    # Configuración del campo 'telefono'
    telefono = forms.CharField(
        label='Teléfono',
        max_length=15,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'type':'number'}),
        required=True,
    )
    
    # Configuración del campo 'rol'
    rol = forms.ChoiceField(
        label='Rol',
        choices=Usuario.ROL_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True,
    )
    
    # Configuración del campo 'es_activo'
    es_activo = forms.BooleanField(
        label='Activo',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )
    
    latitud = forms.FloatField(
        label='Latitud',
        widget=forms.HiddenInput(),
        required=False,
    )

    longitud = forms.FloatField(
        label='Longitud',
        widget=forms.HiddenInput(),
        required=False,
    )
    
    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        
        # Eliminar espacios en blanco al inicio y al final
        nombre = nombre.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not nombre:
            raise ValidationError('El nombre no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el nombre solo contenga letras y números, sin espacios ni símbolos
        if not re.match(r'^[a-zA-Z]+$', nombre):
            raise ValidationError('El nombre solo puede contener letras, sin números ni espacios en blanco ni simbolos.') 
        
        return nombre
    
    def clean_apellido(self):
        apellido = self.cleaned_data.get('apellido')
        
        # Eliminar espacios en blanco al inicio y al final
        apellido = apellido.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not apellido:
            raise ValidationError('El apellido no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el apellido solo contenga letras y números, sin espacios ni símbolos
        if not re.match(r'^[a-zA-Z]+$', apellido):
            raise ValidationError('El apellido solo puede contener letras, sin números ni espacios en blanco ni simbolos.') 
        
        return apellido

    def clean_email(self):
        email = self.cleaned_data.get('email')
        # Si estamos editando, permitimos que el email no cambie
        if Usuario.objects.filter(email=email).exclude(id=self.instance.id).exists():
            raise ValidationError('Ya existe un usuario con ese correo electrónico.')
        return email
    
    def clean_dni(self):
        dni = self.cleaned_data.get('dni')

        # Asegúrate de que el DNI sea un número de 8 dígitos
        if dni is not None:
            if len(str(dni)) != 8:
                raise ValidationError('El DNI debe tener exactamente 8 dígitos.')
        
           # Verificación de existencia del DNI en la base de datos, excluyendo el usuario actual
            if Usuario.objects.filter(dni=dni).exclude(id=self.instance.id).exists():
                raise ValidationError('Ya existe un usuario con este DNI.')
            
            if dni < 0:
                raise ValidationError('El DNI debe ser un numero entero positivo')
        return dni
    
    def clean_fecha_nacimiento(self):
        fecha_nacimiento = self.cleaned_data.get('fecha_nacimiento')
        if fecha_nacimiento:
            # Calcula la fecha límite de nacimiento para ser mayor de 15 años
            fecha_limite = date.today() - timedelta(days=15 * 365.25)  # Aproximación de 15 años

            if fecha_nacimiento > fecha_limite:
                raise ValidationError('Debes tener al menos 15 años para registrarte.')

        return fecha_nacimiento

    def clean_telefono(self):
        telefono = self.cleaned_data.get('telefono')
        if not telefono.isdigit():
            raise ValidationError('El teléfono solo puede contener números.')
        return telefono

    def save(self, commit=True):
        usuario = super().save(commit=False)
        if 'es_activo' in self.cleaned_data:
            usuario.es_activo = self.cleaned_data['es_activo']
        if commit:
            usuario.save()
        return usuario
    
    def __init__(self, *args, **kwargs):
        super(EdicionUsuarioForm, self).__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                # Evitamos aplicar 'form-control' a tipos de campo que no lo requieren
                if not isinstance(field.widget, forms.CheckboxInput):
                    field.widget.attrs.update({'class': 'form-control'})


# FORMULARIO DE CONTACTO
class ContactoForm(forms.Form):
    
    # Configuración del campo 'nombre'
    nombre = forms.CharField(
        label='Nombre',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'apellido' 
    apellido = forms.CharField(
        label='Apellido',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'email' 
    email = forms.EmailField(
        label='Correo electrónico',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'type':'email'}),
        required=True,
    )
    
    # Configuración del campo 'asunto' con validación de longitud
    asunto = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'type':'text', 'rows':'3'}),
        required=True,  # Hace que el campo sea obligatorio
        min_length=10,  # Longitud mínima de 10 caracteres
        max_length=100,  # Longitud máxima de 30 caracteres (ajustable según necesidad)
        error_messages={
            'min_length': 'El asunto debe tener al menos 10 caracteres.',
            'max_length': 'El asunto no puede tener más de 50 caracteres.',
        }
    )

    # Campo Captcha
    captcha = CaptchaField()  # Agrega el campo Captcha
    
    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        
        # Eliminar espacios en blanco al inicio y al final
        nombre = nombre.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not nombre:
            raise ValidationError('El nombre no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el nombre solo contenga letras, sin números ni espacios
        if not re.match(r'^[a-zA-Z]+$', nombre):
            raise ValidationError('El nombre solo puede contener letras, sin números ni espacios en blanco ni símbolos.') 
        
        return nombre
    
    def clean_apellido(self):
        apellido = self.cleaned_data.get('apellido')
        
        # Eliminar espacios en blanco al inicio y al final
        apellido = apellido.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not apellido:
            raise ValidationError('El apellido no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el apellido solo contenga letras, sin números ni espacios
        if not re.match(r'^[a-zA-Z]+$', apellido):
            raise ValidationError('El apellido solo puede contener letras, sin números ni espacios en blanco ni símbolos.') 
        
        return apellido
    
    def __init__(self, *args, **kwargs):
        super(ContactoForm, self).__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                field.widget.attrs.update({'class': 'form-control'})

# FORMULARIO PARA OLVIDÉ MI CONTRASEÑA
class OlvidoContrasenaForm(forms.Form):
    email = forms.EmailField(
        label='Correo electrónico',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'type': 'email'}),
        required=True,
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not Usuario.objects.filter(email=email).exists():
            raise ValidationError("No hay ningún usuario registrado con ese correo electrónico.")
        return email
    
    def __init__(self, *args, **kwargs):
        super(OlvidoContrasenaForm, self).__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                field.widget.attrs.update({'class': 'form-control'})

# FORMULARIO PARA EL RESTABLECIMIENTO DE LA CONTRASEÑA
class RestablecerContrasenaForm(forms.Form):
    nueva_contrasena = forms.CharField(
        label='Nueva Contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=True,
    )
    confirmar_contrasena = forms.CharField(
        label='Confirmar Contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=True,
    )

    def clean(self):
        cleaned_data = super().clean()
        nueva_contrasenia = cleaned_data.get('nueva_contrasena')
        confirmar_nueva_contrasenia = cleaned_data.get('confirmar_contrasena')  # Corrige el nombre aquí

        # Validación de longitud mínima de la nueva contraseña
        if nueva_contrasenia and len(nueva_contrasenia) < 8:
            self.add_error('nueva_contrasena', 'La nueva contraseña es demasiado corta. Debe contener por lo menos 8 caracteres.')

        # Validación de coincidencia de contraseñas
        if nueva_contrasenia != confirmar_nueva_contrasenia:
            self.add_error('confirmar_contrasena', 'Las nuevas contraseñas no coinciden.')  # Corrige el nombre aquí

        return cleaned_data
    
    
    def __init__(self, *args, **kwargs):
        super(RestablecerContrasenaForm, self).__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                field.widget.attrs.update({'class': 'form-control'})

# FORMULARIO PARA EDITAR MIS DATOS PERSONALES (CLIENTE)
class MisDatosPersonalesForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['nombre', 'apellido', 'email', 'telefono', 'genero', 'latitud', 'longitud']
    
    # Configuración del campo 'nombre'    
    nombre = forms.CharField(
        label='Nombre',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'apellido'
    apellido = forms.CharField(
        label='Apellido',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'email'
    email = forms.EmailField(
        label='Correo electrónico',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'type':'email'}),
        required=True,
    )
    
    # Configuración del campo 'telefono'
    telefono = forms.CharField(
        label='Teléfono',
        max_length=15,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'type':'number'}),
        required=True,
    )
    
    # Configuración del campo 'genero'
    genero = forms.ChoiceField(
        label='Género',
        choices=Usuario.GENERO_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True,
    )
    
    # Configuración del campo 'latitud' (readonly y deshabilitado)
    latitud = forms.FloatField(
        label='Latitud',
        widget=forms.HiddenInput(),
        required=False,
    )

    # Configuración del campo 'longitud' (readonly y deshabilitado)
    longitud = forms.FloatField(
        label='Longitud',
        widget=forms.HiddenInput(),
        required=False,
    )
    
    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        
        # Eliminar espacios en blanco al inicio y al final
        nombre = nombre.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not nombre:
            raise ValidationError('El nombre no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el nombre solo contenga letras y números, sin espacios ni símbolos
        if not re.match(r'^[a-zA-Z]+$', nombre):
            raise ValidationError('El nombre solo puede contener letras, sin números ni espacios en blanco ni simbolos.') 
        
        return nombre
    
    def clean_apellido(self):
        apellido = self.cleaned_data.get('apellido')
        
        # Eliminar espacios en blanco al inicio y al final
        apellido = apellido.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not apellido:
            raise ValidationError('El apellido no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el apellido solo contenga letras y números, sin espacios ni símbolos
        if not re.match(r'^[a-zA-Z]+$', apellido):
            raise ValidationError('El apellido solo puede contener letras, sin números ni espacios en blanco ni simbolos.') 
        
        return apellido
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        # Si estamos editando, permitimos que el email no cambie
        if Usuario.objects.filter(email=email).exclude(id=self.instance.id).exists():
            raise ValidationError('Ya existe un usuario con ese correo electrónico.')
        return email

    def clean_telefono(self):
        telefono = self.cleaned_data.get('telefono')
        if not telefono.isdigit():
            raise ValidationError('El teléfono solo puede contener números.')
        return telefono
    
    def __init__(self, *args, **kwargs):
        super(MisDatosPersonalesForm, self).__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                # Evitamos aplicar 'form-control' a tipos de campo que no lo requieren
                if not isinstance(field.widget, forms.CheckboxInput):
                    field.widget.attrs.update({'class': 'form-control'})


# FORMULARIO PARA EDITAR MIS DATOS (ADMINISTRADOR, PELUQUERO)
class MisDatosForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['nombre', 'apellido', 'email', 'telefono','genero', 'latitud', 'longitud', 'fecha_disponible']
    
    # Configuración del campo 'nombre'    
    nombre = forms.CharField(
        label='Nombre',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'apellido'
    apellido = forms.CharField(
        label='Apellido',
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
    )
    
    # Configuración del campo 'email'
    email = forms.EmailField(
        label='Correo electrónico',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'type':'email'}),
        required=True,
    )
    
    # Configuración del campo 'telefono'
    telefono = forms.CharField(
        label='Teléfono',
        max_length=15,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'type':'number'}),
        required=True,
    )
    
    # Configuración del campo 'genero'
    genero = forms.ChoiceField(
        label='Género',
        choices=Usuario.GENERO_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True,
    )
    
    # Configuración del campo 'latitud' (readonly y deshabilitado)
    latitud = forms.FloatField(
        label='Latitud',
        widget=forms.HiddenInput(),
        required=False,
    )

    # Configuración del campo 'longitud' (readonly y deshabilitado)
    longitud = forms.FloatField(
        label='Longitud',
        widget=forms.HiddenInput(),
        required=False,
    )
    
    # Configuración del campo fecha_disponible
    fecha_disponible = forms.DateField(
        widget=forms.TextInput(  # Usar TextInput en lugar de SelectDateWidget
            attrs={
                'type': 'text',  # Asegúrate de que el campo sea de tipo texto
                'class': 'form-control'  
            }
        ),
        required=False,
    )
    
    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        
        # Eliminar espacios en blanco al inicio y al final
        nombre = nombre.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not nombre:
            raise ValidationError('El nombre no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el nombre solo contenga letras y números, sin espacios ni símbolos
        if not re.match(r'^[a-zA-Z]+$', nombre):
            raise ValidationError('El nombre solo puede contener letras, sin números ni espacios en blanco ni simbolos.') 
        
        return nombre
    
    def clean_apellido(self):
        apellido = self.cleaned_data.get('apellido')
        
        # Eliminar espacios en blanco al inicio y al final
        apellido = apellido.strip()
        
        # Verifica si el campo quedó vacío después de eliminar espacios
        if not apellido:
            raise ValidationError('El apellido no puede estar vacío o contener solo espacios en blanco.')
        
        # Validar que el apellido solo contenga letras y números, sin espacios ni símbolos
        if not re.match(r'^[a-zA-Z]+$', apellido):
            raise ValidationError('El apellido solo puede contener letras, sin números ni espacios en blanco ni simbolos.') 
        
        return apellido
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        # Si estamos editando, permitimos que el email no cambie
        if Usuario.objects.filter(email=email).exclude(id=self.instance.id).exists():
            raise ValidationError('Ya existe un usuario con ese correo electrónico.')
        return email

    def clean_telefono(self):
        telefono = self.cleaned_data.get('telefono')
        if not telefono.isdigit():
            raise ValidationError('El teléfono solo puede contener números.')
        return telefono
    
    # Validación personalizada para asegurarse de que la fecha no sea anterior a hoy
    def clean_fecha_disponible(self):
        fecha_turno = self.cleaned_data.get('fecha_disponible')
        today = date.today()

        # Si no se ha proporcionado fecha, se permite (fecha_disponible puede estar vacía)
        if fecha_turno:
            if fecha_turno < today:
                raise ValidationError('La fecha no puede ser anterior a hoy.')

        return fecha_turno
    
    def __init__(self, *args, **kwargs):
        super(MisDatosForm, self).__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                # Evitamos aplicar 'form-control' a tipos de campo que no lo requieren
                if not isinstance(field.widget, forms.CheckboxInput):
                    field.widget.attrs.update({'class': 'form-control'})