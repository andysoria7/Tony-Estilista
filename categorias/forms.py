from django import forms
from .models import Categoria

# FORMULARIO ALTA DE CATEGORIA
class AltaCategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre_categoria', 'descripcion_categoria']
    
    # Configuración del campo 'nombre_categoria'
    nombre_categoria = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True  # Hace que el campo sea obligatorio
    )
    
    # Configuración del campo 'descripcion_categoria' con validación de longitud
    descripcion_categoria = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'type':'text', 'rows':'3'}),
        required=True,  # Hace que el campo sea obligatorio
        min_length=10,  # Longitud mínima de 10 caracteres
        max_length=50,  # Longitud máxima de 30 caracteres (ajustable según necesidad)
        error_messages={
            'min_length': 'La descripción de la categoría debe tener al menos 10 caracteres.',
            'max_length': 'La descripción de la categoría no puede tener más de 50 caracteres.',
        }
    )
    
    # Sobrescribiendo el método para personalizar la validación si es necesario
    def clean_nombre_categoria(self):
        nombre = self.cleaned_data.get('nombre_categoria')
        # Validaciones adicionales si son necesarias
        if Categoria.objects.filter(nombre_categoria=nombre).exists():
            raise forms.ValidationError("Ya existe una categoría con este nombre.")
        return nombre
    
    def __init__(self, *args, **kwargs):
        super(AltaCategoriaForm, self).__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                field.widget.attrs.update({'class': 'form-control'})

# FORMULARIO EDICION DE CATEGORIA
class EditarCategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre_categoria', 'descripcion_categoria']
    
    # Configuración del campo 'nombre_categoria' para edición
    nombre_categoria = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'type':'text'}),
        required=True  # Hace que el campo sea obligatorio
    )
    
    # Configuración del campo 'descripcion_categoria' para edición con validación de longitud
    descripcion_categoria = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'type':'text', 'rows':'3'}),
        required=True,  # Campo obligatorio
        min_length=10,  # Longitud mínima de 10 caracteres
        max_length=50,  # Longitud máxima de 50 caracteres
        error_messages={
            'min_length': 'La descripción de la categoría debe tener al menos 10 caracteres.',
            'max_length': 'La descripción de la categoría no puede tener más de 50 caracteres.',
        }
    )
    
    # Sobrescribiendo el método para personalizar la validación si es necesario
    def clean_nombre_categoria(self):
        nombre_categoria = self.cleaned_data.get('nombre_categoria')
        # Si estamos editando, permitimos que nombre_categoria no cambie
        if Categoria.objects.filter(nombre_categoria=nombre_categoria).exclude(id=self.instance.id).exists():
            raise forms.ValidationError('Ya existe una categoria con este nombre.')
        return nombre_categoria
    
    def __init__(self, *args, **kwargs):
        super(EditarCategoriaForm, self).__init__(*args, **kwargs)
        
        # Recorremos todos los campos del formulario
        for field_name, field in self.fields.items():
            # Si el campo tiene errores, agregamos la clase 'is-invalid'
            if self.errors.get(field_name):
                field.widget.attrs.update({'class': 'form-control is-invalid'})
            else:
                field.widget.attrs.update({'class': 'form-control'})