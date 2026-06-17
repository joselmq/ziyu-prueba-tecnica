from django import forms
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
        self.fields["jardinero"].queryset = Jardinero.objects.filter(activo=True)
        self.fields["fecha_agendada"].input_formats = ["%Y-%m-%dT%H:%M"]
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-select")
        self.fields["fecha_agendada"].widget.attrs["class"] = "form-control"
