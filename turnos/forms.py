from datetime import date, datetime, time
from django import forms
from .models import Turno
from usuarios.models import Usuario
from servicios.models import Servicio
from django.core.exceptions import ValidationError
import re

# FORMULARIO DE ALTA DE TURNO (ADMINISTRADOR, PELUQUERO)
class AltaTurnoForm(forms.ModelForm):
    class Meta:
        model = Turno
        fields = ['usuario','peluquero', 'servicios', 'fecha_turno', 'hora_turno', 'estado_turno']
        
    # Configuracion del campo usuario
    usuario = forms.ModelChoiceField(
        # queryset=Usuario.objects.all(),
        queryset=Usuario.objects.filter(rol='Cliente', es_activo=True),  # Filtra solo los clientes activos
        widget=forms.Select(attrs={'class':'form-control'}), 
        label="Clientes", 
        required=True, 
        empty_label=None,)
    
     # Configuración del campo servicios
    servicios = forms.ModelMultipleChoiceField(
        queryset=Servicio.objects.filter(activo_servicio=True),  # Filtra solo los servicios activos
        widget=forms.CheckboxSelectMultiple,
        label="Servicios",
        required=True
    )
    
    # Configuración del campo fecha_turno
    fecha_turno = forms.DateField(
        initial=date.today,
        widget=forms.SelectDateWidget(
            years=range(date.today().year, date.today().year + 1), # Asegúrate de que este formato sea el que necesitas
            attrs={
                'type': 'date',
                'class': 'form-control'  
            }
        ),
        label="Fecha del turno",
        required=True,
    )
    # Configuracion del campo hora_turno
    HORA_CHOICES = [(f"{hour:02}:00", f"{hour:02}:00") for hour in range(9, 21)]  # Genera opciones de 09:00 a 20:00

    hora_turno = forms.ChoiceField(
        choices=HORA_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Hora del turno",
        required=True,
    )
    
    # Configuracion del campo estado_turno
    estado_turno = forms.ChoiceField(
        choices=[('pendiente', 'Pendiente'), ('aprobado', 'Aprobado'), ('completado', 'Completado')], 
        widget=forms.Select(attrs={'class':'form-control'}), 
        label="Estado del turno", 
        required=True,)
    
    # Configuración del campo peluquero (solo Administradores y Peluqueros)
    peluquero = forms.ModelChoiceField(
        queryset=Usuario.objects.filter(rol__in=['Administrador', 'Peluquero'], es_activo=True),  # Filtra solo los administradores y peluqueros activos
        widget=forms.Select(attrs={'class':'form-control'}),
        label="Peluqueros",
        required=True,
        empty_label=None,
    )
    
    def clean(self):
        cleaned_data = super().clean()
        fecha_turno = cleaned_data.get('fecha_turno')
        hora_turno = cleaned_data.get('hora_turno')
        peluquero = cleaned_data.get('peluquero')
        usuario = cleaned_data.get('usuario')
        servicios = cleaned_data.get('servicios')  # Obtener los servicios seleccionados
        
        # 1. Validar si el cliente (usuario) está activo
        if usuario and not usuario.es_activo:
            self.add_error('usuario', 'El cliente seleccionado tiene la cuenta inactiva.')
        
        # Diccionario para almacenar cuántos servicios de cada categoría se seleccionaron
        categorias_seleccionadas = {}
        
        # 2. Validar si el peluquero está activo y disponible
        if peluquero:
            if not peluquero.es_activo:
                self.add_error('peluquero', 'El peluquero seleccionado tiene la cuenta inactiva.')

            # Validación de disponibilidad del peluquero en la fecha del turno
            if peluquero.fecha_disponible and peluquero.fecha_disponible == fecha_turno:
                self.add_error('peluquero', 'El peluquero seleccionado no está disponible para esta fecha.')

        if fecha_turno and hora_turno and peluquero and usuario:
            # Verificar si el peluquero ya tiene un turno agendado para esta fecha y hora con estado "pendiente" o "aprobado"
            turno_existente_peluquero = Turno.objects.filter(
                fecha_turno=fecha_turno,
                hora_turno=hora_turno,
                peluquero=peluquero,
                estado_turno__in=['pendiente', 'aprobado']  # Solo valida para estos estados
            ).exists()

            if turno_existente_peluquero:
                self.add_error('peluquero', 'El peluquero ya tiene un turno agendado para esta fecha y hora.')

            # Verificar si el cliente ya tiene un turno agendado para esta fecha y hora con estado "pendiente" o "aprobado"
            turno_existente_cliente = Turno.objects.filter(
                fecha_turno=fecha_turno,
                hora_turno=hora_turno,
                usuario=usuario,  # Aquí se verifica solo con el usuario
                estado_turno__in=['pendiente', 'aprobado']  # Solo valida para estos estados
            ).exists()

            if turno_existente_cliente:
                self.add_error('usuario', 'El cliente ya tiene un turno agendado para esta fecha y hora.')
            
        # Recorrer los servicios seleccionados
        if servicios:
            for servicio in servicios:
                categoria = servicio.categoria  # Suponiendo que el servicio tiene un campo ForeignKey 'categoria'
                
                # Incrementar el contador de servicios por categoría
                if categoria in categorias_seleccionadas:
                    categorias_seleccionadas[categoria] += 1
                else:
                    categorias_seleccionadas[categoria] = 1

        # Verificar si hay más de un servicio en la misma categoría
        for categoria, count in categorias_seleccionadas.items():
            if count > 1:
                self.add_error('servicios', f"No puedes seleccionar más de un servicio en la categoría '{categoria.nombre_categoria}'.")

        return cleaned_data

    # Validación personalizada para el campo hora_turno
    def clean_hora_turno(self):
        hora_turno = self.cleaned_data.get('hora_turno')
        fecha_turno = self.cleaned_data.get('fecha_turno')

        # Verificar que el formato sea HH:MM usando regex
        pattern = re.compile(r'^\d{2}:\d{2}$')
        if not pattern.match(hora_turno):
            raise ValidationError('La hora debe tener el formato HH:MM.')

        # Verificar que la hora sea válida
        try:
            horas, minutos = map(int, hora_turno.split(':'))
            if horas < 0 or horas > 23 or minutos < 0 or minutos > 59:
                raise ValidationError('La hora debe ser válida (entre 00:00 y 23:59).')

            # Verificar que la hora esté dentro del horario permitido (09:00 a 21:00)
            if not (9 <= horas <= 20):
                raise ValidationError('La hora debe estar entre las 09:00 y las 20:00.')
            
            # Si la hora es 21:00, los minutos deben ser 00 (la peluquería cierra a las 20:00)
            if horas == 20 and minutos > 0:
                raise ValidationError('La peluquería cierra a las 20:00. Los minutos deben ser 00.')
            
            # Validar si la fecha del turno es hoy
            today = date.today()
            if fecha_turno == today:
                # Obtener la hora actual
                hora_actual = datetime.now().time()

                # Crear un objeto time con la hora del turno ingresada
                hora_turno_obj = time(horas, minutos)

                # Verificar si la hora del turno ya pasó
                if hora_turno_obj <= hora_actual:
                    raise ValidationError('La hora seleccionada ya pasó para el día de hoy.')

        except ValueError:
            raise ValidationError('La hora ingresada no es válida.')

        return hora_turno
    
    # Validación personalizada para asegurarse de que la fecha no sea anterior a hoy
    def clean_fecha_turno(self):
        fecha_turno = self.cleaned_data.get('fecha_turno')
        today = date.today()

        if fecha_turno < today:
            raise ValidationError('La fecha no puede ser anterior a hoy.')

        return fecha_turno
    
    # Sobrescribir el método label_from_instance para mostrar nombre y precio
    # Sobrescribir el método __init__ para agregar clases de validación
    def __init__(self, *args, **kwargs):
        super(AltaTurnoForm, self).__init__(*args, **kwargs)
        
        # Aplicamos la clase 'is-invalid' a los campos que tengan errores
        for field_name, field in self.fields.items():
            # Si el campo tiene errores y el widget permite clases CSS
            if self.errors.get(field_name):
                if hasattr(field.widget, 'attrs'):
                    # Solo aplicamos la clase 'is-invalid' si el widget tiene un atributo 'class'
                    if 'class' in field.widget.attrs:
                        field.widget.attrs['class'] += ' is-invalid'
            else:
                # Si no hay errores, nos aseguramos de que tenga la clase form-control si corresponde
                if hasattr(field.widget, 'attrs'):
                    if 'class' in field.widget.attrs:
                        field.widget.attrs['class'] = 'form-control'
        
        # Personalización del label para el campo servicios
        self.fields['servicios'].label_from_instance = self.label_servicio
    
    def label_servicio(self, servicio):
        return f"{servicio.nombre_servicio} - ${servicio.precio_servicio} ({servicio.categoria.nombre_categoria})"
    

# FORMULARIO DE EDICION DE TURNO (ADMINISTRADOR, PELUQUERO)
class EditarTurnoForm(forms.ModelForm):
    class Meta:
        model = Turno
        fields = ['peluquero','servicios', 'fecha_turno', 'hora_turno', 'estado_turno']
        
    # Configuración del campo servicios
    servicios = forms.ModelMultipleChoiceField(
        queryset=Servicio.objects.filter(activo_servicio=True),  # Filtra solo los servicios activos
        widget=forms.CheckboxSelectMultiple,
        label="Servicios",
        required=True
    )
    
    # Configuración del campo fecha_turno
    fecha_turno = forms.DateField(
        widget=forms.SelectDateWidget(
            years=range(date.today().year, date.today().year + 1), # Asegúrate de que este formato sea el que necesitas
            attrs={
                'type': 'date',
                'class': 'form-control'   
            }
        ),
        label="Fecha del turno",
        required=True,
    )
    
    # Configuracion del campo hora_turno
    HORA_CHOICES = [(f"{hour:02}:00", f"{hour:02}:00") for hour in range(9, 21)]  # Genera opciones de 09:00 a 20:00

    hora_turno = forms.ChoiceField(
        choices=HORA_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Hora del turno",
        required=True,
    )
    
    # Configuracion del campo estado_turno
    estado_turno = forms.ChoiceField(
        choices=[('pendiente', 'Pendiente'), ('aprobado', 'Aprobado'), ('completado', 'Completado')], 
        widget=forms.Select(attrs={'class':'form-control'}), 
        label="Estado del turno", 
        required=True)
    
    # Configuración del campo peluquero (solo Administradores y Peluqueros)
    peluquero = forms.ModelChoiceField(
        queryset=Usuario.objects.filter(rol__in=['Administrador', 'Peluquero'], es_activo=True),  # Filtra solo los administradores y peluqueros activos
        widget=forms.Select(attrs={'class':'form-control'}),
        label="Peluquero",
        required=True,
        empty_label=None,
    )
    
    # Validación para verificar conflictos de turnos
    def clean(self):
        cleaned_data = super().clean()
        fecha_turno = cleaned_data.get('fecha_turno')
        hora_turno = cleaned_data.get('hora_turno')
        peluquero = cleaned_data.get('peluquero')
        servicios = cleaned_data.get('servicios')  # Obtener los servicios seleccionados
        usuario = self.instance.usuario  # Obtener el usuario relacionado al turno actual
        
        # Diccionario para almacenar cuántos servicios de cada categoría se seleccionaron
        categorias_seleccionadas = {}
        
        # 2. Validar si el peluquero está activo y disponible
        if peluquero:
            if not peluquero.es_activo:
                self.add_error('peluquero', 'El peluquero seleccionado tiene la cuenta inactiva.')

            # Validación de disponibilidad del peluquero en la fecha del turno
            if peluquero.fecha_disponible and peluquero.fecha_disponible == fecha_turno:
                self.add_error('peluquero', 'El peluquero seleccionado no está disponible para esta fecha.')

        if fecha_turno and hora_turno and peluquero:
            # Verificar si el peluquero ya tiene un turno agendado para esta fecha y hora, excluyendo el turno actual
            turno_id = self.instance.id  # ID del turno actual
            turno_existente_peluquero = Turno.objects.filter(
                fecha_turno=fecha_turno,
                hora_turno=hora_turno,
                peluquero=peluquero,
                estado_turno__in=['pendiente', 'aprobado']  # Solo validamos los turnos en estos estados
            ).exclude(id=turno_id).exists()

            if turno_existente_peluquero:
                self.add_error('peluquero', 'El peluquero ya tiene un turno agendado para esta fecha y hora.')

            # Si deseas verificar que el cliente también no tenga conflictos
            usuario = cleaned_data.get('usuario')
            turno_existente_cliente = Turno.objects.filter(
                fecha_turno=fecha_turno,
                hora_turno=hora_turno,
                usuario=usuario,  # Asegúrate de que este campo esté definido en el modelo
                estado_turno__in=['pendiente', 'aprobado']  # Solo validamos los turnos en estos estados
            ).exclude(id=turno_id).exists()

            if turno_existente_cliente:
                self.add_error('usuario', 'El cliente ya tiene un turno agendado para esta fecha y hora.')
        
        # Recorrer los servicios seleccionados
        if servicios:
            for servicio in servicios:
                categoria = servicio.categoria  # Suponiendo que el servicio tiene un campo ForeignKey 'categoria'
                
                # Incrementar el contador de servicios por categoría
                if categoria in categorias_seleccionadas:
                    categorias_seleccionadas[categoria] += 1
                else:
                    categorias_seleccionadas[categoria] = 1

        # Verificar si hay más de un servicio en la misma categoría
        for categoria, count in categorias_seleccionadas.items():
            if count > 1:
                self.add_error('servicios', f"No puedes seleccionar más de un servicio en la categoría '{categoria.nombre_categoria}'.")

        return cleaned_data
    
    # Validación personalizada para el campo hora_turno
    def clean_hora_turno(self):
        hora_turno = self.cleaned_data.get('hora_turno')
        fecha_turno = self.cleaned_data.get('fecha_turno')
        
        # Verifica si el campo `hora_turno` fue modificado
        if self.instance and hora_turno == self.instance.hora_turno and fecha_turno == self.instance.fecha_turno:
            return hora_turno  # No aplicar validaciones si no se ha cambiado

        # Validación del formato y los límites de la hora
        pattern = re.compile(r'^\d{2}:\d{2}$')
        if not pattern.match(hora_turno):
            raise ValidationError('La hora debe tener el formato HH:MM.')

        try:
            horas, minutos = map(int, hora_turno.split(':'))
            if horas < 0 or horas > 23 or minutos < 0 or minutos > 59:
                raise ValidationError('La hora debe ser válida (entre 00:00 y 23:59).')

            if not (9 <= horas <= 20):
                raise ValidationError('La hora debe estar entre las 09:00 y las 20:00.')
            
            if horas == 20 and minutos > 0:
                raise ValidationError('La peluquería cierra a las 20:00. Los minutos deben ser 00.')

            # Verifica si la fecha del turno es hoy y si la hora ya pasó
            today = date.today()
            if fecha_turno == today:
                hora_actual = datetime.now().time()
                hora_turno_obj = time(horas, minutos)
                if hora_turno_obj <= hora_actual:
                    raise ValidationError('La hora seleccionada ya pasó para el día de hoy.')

        except ValueError:
            raise ValidationError('La hora ingresada no es válida.')

        return hora_turno
    
    # Validación personalizada para asegurarse de que la fecha no sea anterior a hoy
    def clean_fecha_turno(self):
        fecha_turno = self.cleaned_data.get('fecha_turno')
        today = date.today()

        # Verifica si el campo `fecha_turno` fue modificado
        if self.instance and fecha_turno == self.instance.fecha_turno:
            return fecha_turno  # No aplicar validaciones si no se ha cambiado

        if fecha_turno < today:
            raise ValidationError('La fecha no puede ser anterior a hoy.')

        return fecha_turno
    
    # Sobrescribir el método label_from_instance para mostrar nombre y precio
    # Sobrescribir el método __init__ para agregar clases de validación
    def __init__(self, *args, **kwargs):
        super(EditarTurnoForm, self).__init__(*args, **kwargs)
        
        # Aplicamos la clase 'is-invalid' a los campos que tengan errores
        for field_name, field in self.fields.items():
            # Si el campo tiene errores y el widget permite clases CSS
            if self.errors.get(field_name):
                if hasattr(field.widget, 'attrs'):
                    # Solo aplicamos la clase 'is-invalid' si el widget tiene un atributo 'class'
                    if 'class' in field.widget.attrs:
                        field.widget.attrs['class'] += ' is-invalid'
            else:
                # Si no hay errores, nos aseguramos de que tenga la clase form-control si corresponde
                if hasattr(field.widget, 'attrs'):
                    if 'class' in field.widget.attrs:
                        field.widget.attrs['class'] = 'form-control'
        
        # Personalización del label para el campo servicios
        self.fields['servicios'].label_from_instance = self.label_servicio
    
    def label_servicio(self, servicio):
        return f"{servicio.nombre_servicio} - ${servicio.precio_servicio} ({servicio.categoria.nombre_categoria})"

#------------------------------------ FORMULARIO DE CLIENTES -----------------------------------------------------------------------------

# FORMULARIO DE ALTA DE TURNO PARA USUARIOS TIPO CLIENTE

class AltaMiTurnoForm(forms.ModelForm):
    class Meta:
        model = Turno
        fields = ['servicios', 'fecha_turno', 'hora_turno','peluquero']
    
    # Configuracion del campo servicios
    servicios = forms.ModelMultipleChoiceField(
        queryset=Servicio.objects.filter(activo_servicio=True),  # Filtra solo los servicios activos
        widget=forms.CheckboxSelectMultiple,
        label="Servicios",
        required=True
    )
    
    # Configuración del campo fecha_turno
    fecha_turno = forms.DateField(
        initial=date.today,
        widget=forms.TextInput(  # Usar TextInput en lugar de SelectDateWidget
            attrs={
                'type': 'text',  # Asegúrate de que el campo sea de tipo texto
                'class': 'form-control'  
            }
        ),
        label="Fecha del turno",
        required=True,
)
    
    # Configuracion del campo hora_turno
    HORA_CHOICES = [(f"{hour:02}:00", f"{hour:02}:00") for hour in range(9, 21)]  # Genera opciones de 09:00 a 20:00

    hora_turno = forms.ChoiceField(
        choices=HORA_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Hora del turno",
        required=True,
    )
    
    # Configuración del campo peluquero (solo Administradores y Peluqueros)
    peluquero = forms.ModelChoiceField(
        queryset=Usuario.objects.filter(rol__in=['Administrador', 'Peluquero'], es_activo=True),  # Filtra solo los administradores y peluqueros activos
        widget=forms.Select(attrs={'class':'form-control'}),
        label="Peluquero",
        required=True,
        empty_label=None,
    )
    
    # Validación para verificar conflictos de turnos
    def clean(self):
        cleaned_data = super().clean()
        fecha_turno = cleaned_data.get('fecha_turno')
        hora_turno = cleaned_data.get('hora_turno')
        peluquero = cleaned_data.get('peluquero')
        servicios = cleaned_data.get('servicios')  # Obtener los servicios seleccionados
        
        # Diccionario para almacenar cuántos servicios de cada categoría se seleccionaron
        categorias_seleccionadas = {}
        
        # 2. Validar si el peluquero está activo y disponible
        if peluquero:
            if not peluquero.es_activo:
                self.add_error('peluquero', 'El peluquero seleccionado tiene la cuenta inactiva.')

            # Validación de disponibilidad del peluquero en la fecha del turno
            if peluquero.fecha_disponible and peluquero.fecha_disponible == fecha_turno:
                self.add_error('peluquero', 'El peluquero seleccionado no está disponible para esta fecha.')

        if fecha_turno and hora_turno and peluquero:
            # Verificar si el peluquero ya tiene un turno agendado para esta fecha y hora
            turno_id = self.instance.id  # ID del turno actual (si existe)
            turno_existente_peluquero = Turno.objects.filter(
                fecha_turno=fecha_turno,
                hora_turno=hora_turno,
                peluquero=peluquero,
                estado_turno__in=['pendiente', 'aprobado']  # Solo validamos los turnos en estos estados
            ).exclude(id=turno_id).exists()

            if turno_existente_peluquero:
                self.add_error('peluquero', 'El peluquero ya tiene un turno agendado para esta fecha y hora.')
        
        # Recorrer los servicios seleccionados
        if servicios:
            for servicio in servicios:
                categoria = servicio.categoria  # Suponiendo que el servicio tiene un campo ForeignKey 'categoria'
                
                # Incrementar el contador de servicios por categoría
                if categoria in categorias_seleccionadas:
                    categorias_seleccionadas[categoria] += 1
                else:
                    categorias_seleccionadas[categoria] = 1

        # Verificar si hay más de un servicio en la misma categoría
        for categoria, count in categorias_seleccionadas.items():
            if count > 1:
                self.add_error('servicios', f"No puedes seleccionar más de un servicio en la categoría '{categoria.nombre_categoria}'.")

        return cleaned_data

    
    # Validación personalizada para el campo hora_turno
    def clean_hora_turno(self):
        hora_turno = self.cleaned_data.get('hora_turno')
        fecha_turno = self.cleaned_data.get('fecha_turno')

        # Verificar que el formato sea HH:MM usando regex
        pattern = re.compile(r'^\d{2}:\d{2}$')
        if not pattern.match(hora_turno):
            raise ValidationError('La hora debe tener el formato HH:MM.')

        # Verificar que la hora sea válida
        try:
            horas, minutos = map(int, hora_turno.split(':'))
            if horas < 0 or horas > 23 or minutos < 0 or minutos > 59:
                raise ValidationError('La hora debe ser válida (entre 00:00 y 23:59).')

            # Verificar que la hora esté dentro del horario permitido (09:00 a 21:00)
            if not (9 <= horas <= 20):
                raise ValidationError('La hora debe estar entre las 09:00 y las 20:00.')
            
            # Si la hora es 21:00, los minutos deben ser 00 (la peluquería cierra a las 20:00)
            if horas == 20 and minutos > 0:
                raise ValidationError('La peluquería cierra a las 20:00. Los minutos deben ser 00.')
            
            # Validar si la fecha del turno es hoy
            today = date.today()
            if fecha_turno == today:
                # Obtener la hora actual
                hora_actual = datetime.now().time()

                # Crear un objeto time con la hora del turno ingresada
                hora_turno_obj = time(horas, minutos)

                # Verificar si la hora del turno ya pasó
                if hora_turno_obj <= hora_actual:
                    raise ValidationError('La hora seleccionada ya pasó para el día de hoy.')

        except ValueError:
            raise ValidationError('La hora ingresada no es válida.')

        return hora_turno
    
    # Validación personalizada para asegurarse de que la fecha no sea anterior a hoy
    def clean_fecha_turno(self):
        fecha_turno = self.cleaned_data.get('fecha_turno')
        today = date.today()

        if fecha_turno < today:
            raise ValidationError('La fecha no puede ser anterior a hoy.')

        return fecha_turno
    
     # Sobrescribir el método save para establecer el estado por defecto
    def save(self, commit=True):
        turno = super(AltaMiTurnoForm, self).save(commit=False)
        turno.estado = 'pendiente'  # Establecer el estado por defecto
        if commit:
            turno.save()
        return turno
    
    # Sobrescribir el método label_from_instance para mostrar nombre y precio
    # Sobrescribir el método __init__ para agregar clases de validación
    def __init__(self, *args, **kwargs):
        super(AltaMiTurnoForm, self).__init__(*args, **kwargs)
        
        # Aplicamos la clase 'is-invalid' a los campos que tengan errores
        for field_name, field in self.fields.items():
            # Si el campo tiene errores y el widget permite clases CSS
            if self.errors.get(field_name):
                if hasattr(field.widget, 'attrs'):
                    # Solo aplicamos la clase 'is-invalid' si el widget tiene un atributo 'class'
                    if 'class' in field.widget.attrs:
                        field.widget.attrs['class'] += ' is-invalid'
            else:
                # Si no hay errores, nos aseguramos de que tenga la clase form-control si corresponde
                if hasattr(field.widget, 'attrs'):
                    if 'class' in field.widget.attrs:
                        field.widget.attrs['class'] = 'form-control'
        
        # Personalización del label para el campo servicios
        self.fields['servicios'].label_from_instance = self.label_servicio
    
    def label_servicio(self, servicio):
        return f"{servicio.nombre_servicio} - ${servicio.precio_servicio} ({servicio.categoria.nombre_categoria})"
    
# FORMULARIO DE EDICION DE TURNO PARA USUARIOS TIPO CLIENTE

class EditarMiTurnoForm(forms.ModelForm):
    class Meta:
        model = Turno
        fields = ['servicios', 'fecha_turno', 'hora_turno','peluquero']
    
    # Configuración del campo servicios
    servicios = forms.ModelMultipleChoiceField(
        queryset=Servicio.objects.filter(activo_servicio=True),  # Filtra solo los servicios activos
        widget=forms.CheckboxSelectMultiple,
        label="Servicios",
        required=True
    )
    
    # Configuración del campo fecha_turno
    fecha_turno = forms.DateField(
        initial=date.today,
        widget=forms.TextInput(  # Usar TextInput en lugar de SelectDateWidget
            attrs={
                'type': 'text',  # Asegúrate de que el campo sea de tipo texto
                'class': 'form-control'  
            }
        ),
        label="Fecha del turno",
        required=True,
)
    
    # Configuracion del campo hora_turno
    HORA_CHOICES = [(f"{hour:02}:00", f"{hour:02}:00") for hour in range(9, 21)]  # Genera opciones de 09:00 a 20:00

    hora_turno = forms.ChoiceField(
        choices=HORA_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Hora del turno",
        required=True,
    )
    
    # Configuración del campo peluquero (solo Administradores y Peluqueros)
    peluquero = forms.ModelChoiceField(
        queryset=Usuario.objects.filter(rol__in=['Administrador', 'Peluquero'], es_activo=True),  # Filtra solo los administradores y peluqueros activos
        widget=forms.Select(attrs={'class':'form-control'}),
        label="Peluquero",
        required=True,
        empty_label=None,
    )
    
    # Validación para verificar conflictos de turnos al editar
    def clean(self):
        cleaned_data = super().clean()
        fecha_turno = cleaned_data.get('fecha_turno')
        hora_turno = cleaned_data.get('hora_turno')
        peluquero = cleaned_data.get('peluquero')
        servicios = cleaned_data.get('servicios')  # Obtener los servicios seleccionados
        
        # Diccionario para almacenar cuántos servicios de cada categoría se seleccionaron
        categorias_seleccionadas = {}
        
        # 2. Validar si el peluquero está activo y disponible
        if peluquero:
            if not peluquero.es_activo:
                self.add_error('peluquero', 'El peluquero seleccionado tiene la cuenta inactiva.')

            # Validación de disponibilidad del peluquero en la fecha del turno
            if peluquero.fecha_disponible and peluquero.fecha_disponible == fecha_turno:
                self.add_error('peluquero', 'El peluquero seleccionado no está disponible para esta fecha.')

        if fecha_turno and hora_turno and peluquero:
            # Obtener el ID del turno que se está editando
            turno_id = self.instance.id  # ID del turno actual (el que se está editando)

            # Verificar si el peluquero ya tiene un turno agendado para esta fecha y hora, excluyendo el turno actual
            turno_existente_peluquero = Turno.objects.filter(
                fecha_turno=fecha_turno,
                hora_turno=hora_turno,
                peluquero=peluquero,
                estado_turno__in=['pendiente', 'aprobado']  # Solo validamos los turnos en estos estados
            ).exclude(id=turno_id).exists()

            if turno_existente_peluquero:
                self.add_error('peluquero', 'El peluquero ya tiene un turno agendado para esta fecha y hora.')
        
        # Recorrer los servicios seleccionados
        if servicios:
            for servicio in servicios:
                categoria = servicio.categoria  # Suponiendo que el servicio tiene un campo ForeignKey 'categoria'
                
                # Incrementar el contador de servicios por categoría
                if categoria in categorias_seleccionadas:
                    categorias_seleccionadas[categoria] += 1
                else:
                    categorias_seleccionadas[categoria] = 1

        # Verificar si hay más de un servicio en la misma categoría
        for categoria, count in categorias_seleccionadas.items():
            if count > 1:
                self.add_error('servicios', f"No puedes seleccionar más de un servicio en la categoría '{categoria.nombre_categoria}'.")

        return cleaned_data
    
    # Validación personalizada para el campo hora_turno
    def clean_hora_turno(self):
        hora_turno = self.cleaned_data.get('hora_turno')
        fecha_turno = self.cleaned_data.get('fecha_turno')

        # Verificar que el formato sea HH:MM usando regex
        pattern = re.compile(r'^\d{2}:\d{2}$')
        if not pattern.match(hora_turno):
            raise ValidationError('La hora debe tener el formato HH:MM.')

        # Verificar que la hora sea válida
        try:
            horas, minutos = map(int, hora_turno.split(':'))
            if horas < 0 or horas > 23 or minutos < 0 or minutos > 59:
                raise ValidationError('La hora debe ser válida (entre 00:00 y 23:59).')

            # Verificar que la hora esté dentro del horario permitido (09:00 a 21:00)
            if not (9 <= horas <= 20):
                raise ValidationError('La hora debe estar entre las 09:00 y las 20:00.')
            
            # Si la hora es 21:00, los minutos deben ser 00 (la peluquería cierra a las 20:00)
            if horas == 20 and minutos > 0:
                raise ValidationError('La peluquería cierra a las 20:00. Los minutos deben ser 00.')
            
            # Validar si la fecha del turno es hoy
            today = date.today()
            if fecha_turno == today:
                # Obtener la hora actual
                hora_actual = datetime.now().time()

                # Crear un objeto time con la hora del turno ingresada
                hora_turno_obj = time(horas, minutos)

                # Verificar si la hora del turno ya pasó
                if hora_turno_obj <= hora_actual:
                    raise ValidationError('La hora seleccionada ya pasó para el día de hoy.')

        except ValueError:
            raise ValidationError('La hora ingresada no es válida.')

        return hora_turno
    
    # Validación personalizada para asegurarse de que la fecha no sea anterior a hoy
    def clean_fecha_turno(self):
        fecha_turno = self.cleaned_data.get('fecha_turno')
        today = date.today()

        if fecha_turno < today:
            raise ValidationError('La fecha no puede ser anterior a hoy.')

        return fecha_turno
    
    # Sobrescribir el método label_from_instance para mostrar nombre y precio
    # Sobrescribir el método __init__ para agregar clases de validación
    def __init__(self, *args, **kwargs):
        super(EditarMiTurnoForm, self).__init__(*args, **kwargs)
        
        # Aplicamos la clase 'is-invalid' a los campos que tengan errores
        for field_name, field in self.fields.items():
            # Si el campo tiene errores y el widget permite clases CSS
            if self.errors.get(field_name):
                if hasattr(field.widget, 'attrs'):
                    # Solo aplicamos la clase 'is-invalid' si el widget tiene un atributo 'class'
                    if 'class' in field.widget.attrs:
                        field.widget.attrs['class'] += ' is-invalid'
            else:
                # Si no hay errores, nos aseguramos de que tenga la clase form-control si corresponde
                if hasattr(field.widget, 'attrs'):
                    if 'class' in field.widget.attrs:
                        field.widget.attrs['class'] = 'form-control'
        
        # Personalización del label para el campo servicios
        self.fields['servicios'].label_from_instance = self.label_servicio
    
    def label_servicio(self, servicio):
        return f"{servicio.nombre_servicio} - ${servicio.precio_servicio} ({servicio.categoria.nombre_categoria})"