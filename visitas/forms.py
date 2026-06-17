from django import forms
from django.utils import timezone
from .models import SolicitudVisita, Jardinero


class SolicitudVisitaForm(forms.ModelForm):
    """Formulario que completa el cliente al solicitar una visita."""

    class Meta:
        model = SolicitudVisita
        fields = ["nombre_cliente", "direccion", "tipo_servicio", "metros_cuadrados", "disponibilidad", "latitud", "longitud"]
        widgets = {
            "disponibilidad": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
            # latitud y longitud se rellenan desde el mapa Leaflet, no el usuario
            "latitud": forms.HiddenInput(),
            "longitud": forms.HiddenInput(),
        }
        labels = {
            "nombre_cliente": "Nombre completo",
            "direccion": "Dirección del jardín",
            "tipo_servicio": "Tipo de servicio",
            "metros_cuadrados": "Metros cuadrados del jardín",
            "disponibilidad": "¿Cuándo puede recibir la visita?",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Formato correcto para el widget datetime-local
        self.fields["disponibilidad"].input_formats = ["%Y-%m-%dT%H:%M"]
        for field in self.fields.values():
            if not isinstance(field.widget, forms.HiddenInput):
                field.widget.attrs.setdefault("class", "form-control")

    def clean_disponibilidad(self):
        disponibilidad = self.cleaned_data["disponibilidad"]
        if disponibilidad < timezone.now():
            raise forms.ValidationError("La disponibilidad no puede ser una fecha pasada.")
        return disponibilidad


class AsignarJardineroForm(forms.ModelForm):
    """Formulario que usa la empresa para asignar jardinero y fecha."""

    class Meta:
        model = SolicitudVisita
        fields = ["jardinero", "fecha_agendada"]
        widgets = {
            "fecha_agendada": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo jardineros activos pueden ser asignados
        self.fields["jardinero"].queryset = Jardinero.objects.filter(activo=True)
        # Ambos son obligatorios al asignar: sin esto se podría dejar una
        # solicitud "asignada" sin jardinero (el bug clásico de A.1.2).
        self.fields["jardinero"].required = True
        self.fields["fecha_agendada"].required = True
        self.fields["fecha_agendada"].input_formats = ["%Y-%m-%dT%H:%M"]
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-select")
        self.fields["fecha_agendada"].widget.attrs["class"] = "form-control"

    def clean_fecha_agendada(self):
        fecha = self.cleaned_data["fecha_agendada"]
        if fecha < timezone.now():
            raise forms.ValidationError("La fecha agendada no puede ser una fecha pasada.")
        return fecha
