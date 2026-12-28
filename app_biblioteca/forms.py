"""Validación de los datos de las altas."""
from django import forms
from django.core.validators import RegexValidator

from .models import Libro, Socio


class LibroForm(forms.ModelForm):
    isbn = forms.CharField(
        validators=[RegexValidator(r"^\d{13}$", "El ISBN debe tener 13 dígitos.")])
    cantidad_total = forms.IntegerField(min_value=1)

    class Meta:
        model = Libro
        fields = ["isbn", "titulo", "autor", "anio_publicacion", "cantidad_total"]

    def save(self, commit=True):
        self.instance.cantidad_disponible = self.instance.cantidad_total
        return super().save(commit)


class SocioForm(forms.ModelForm):
    class Meta:
        model = Socio
        fields = ["numero_socio", "nombre", "apellido", "dni", "email"]
