
from django import forms
from .models import Servicio, Categoria
from django.core.exceptions import ValidationError
import re

# FORMULARIO DE ALTA DE SERVICIO (ADMINISTRADOR)
class AltaServicioForm(forms.ModelForm):
    class Meta:
        model = Servicio
        fields = ['nombre_servicio', 'precio_servicio', 'tiempo_servicio', 'es_paralelo', 'categoria', 'activo_servicio']

    # Configuracion del campo nombre_servicio
    nombre_servicio = forms.CharField(
        max_length=40,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True,
        error_messages={
            'max_length': 'El nombre del servicio no puede tener más de 40 caracteres.'
        }
    )

    # Configuracion del campo precio_servicio
    precio_servicio = forms.IntegerField(  # Cambiado a IntegerField
        widget=forms.NumberInput(attrs={'class': 'form-control', 'type': 'number'}),
        required=True,
        error_messages={
            'required': 'Este campo es obligatorio.',
            'invalid': 'Por favor, ingresa un número entero válido.'
        }
    )

    # Configuracion del campo tiempo_servicio
    tiempo_servicio = forms.CharField(
        widget=forms.NumberInput(attrs={'class': 'form-control', 'type':'number'}),
        required=True,
    )

    # Configuracion del campo es_paralelo
    es_paralelo = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    # Configuracion del campo categoria
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True,
        empty_label=None,  # Esto elimina los '---------'
    )
    
    # Configuracion del campo activo_servicio
    activo_servicio = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )
    
    def clean_precio_servicio(self):
        precio_servicio = self.cleaned_data.get('precio_servicio')
        if precio_servicio < 0:
            raise ValidationError('El precio del servicio debe ser un número positivo.')
        return precio_servicio
    
    def clean_tiempo_servicio(self):
        tiempo_servicio = self.cleaned_data.get('tiempo_servicio')
        if not tiempo_servicio.isdigit():
            raise ValidationError('El tiempo del servicio solo puede contener números enteros.')
        return tiempo_servicio
    
    def __init__(self, *args, **kwargs):
        super(AltaServicioForm, self).__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                # Evitamos aplicar 'form-control' a tipos de campo que no lo requieren
                if not isinstance(field.widget, forms.CheckboxInput):
                    field.widget.attrs.update({'class': 'form-control'})


# FORMULARIO DE EDICION DE SERVICIO (ADMINISTRADOR)
class EditarServicioForm(forms.ModelForm):
    class Meta:
        model = Servicio
        fields = ['nombre_servicio', 'precio_servicio', 'tiempo_servicio', 'es_paralelo', 'categoria', 'activo_servicio']

    # Configuracion del campo nombre_servicio
    nombre_servicio = forms.CharField(
        max_length=40,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        required=True,
        error_messages={
            'max_length': 'El nombre del servicio no puede tener más de 40 caracteres.'
        }
    )

    # Configuracion del campo precio_servicio
    precio_servicio = forms.IntegerField(  # Cambiado a IntegerField
        widget=forms.NumberInput(attrs={'class': 'form-control', 'type': 'number'}),
        required=True,
        error_messages={
            'required': 'Este campo es obligatorio.',
            'invalid': 'Por favor, ingresa un número entero válido.'
        }
    )

    # Configuracion del campo tiempo_servicio
    tiempo_servicio = forms.CharField(
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        required=True,
    )

    # Configuracion del campo es_paralelo
    es_paralelo = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    # Configuracion del campo categoria
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True,
        empty_label=None,  # Esto elimina los '---------'
    )
    
    # Configuracion del campo activo_servicio
    activo_servicio = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )
    
    
    def clean_precio_servicio(self):
        precio_servicio = self.cleaned_data.get('precio_servicio')
        if precio_servicio < 0:
            raise ValidationError('El precio del servicio debe ser un número positivo.')
        return precio_servicio
    
    def clean_tiempo_servicio(self):
        tiempo_servicio = self.cleaned_data.get('tiempo_servicio')
        if not tiempo_servicio.isdigit():
            raise ValidationError('El tiempo del servicio solo puede contener números enteros.')
        return tiempo_servicio
    
    def __init__(self, *args, **kwargs):
        super(EditarServicioForm, self).__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                # Evitamos aplicar 'form-control' a tipos de campo que no lo requieren
                if not isinstance(field.widget, forms.CheckboxInput):
                    field.widget.attrs.update({'class': 'form-control'})