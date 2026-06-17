from datetime import timedelta
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from .models import Jardinero, SolicitudVisita
from .forms import AsignarJardineroForm
from .utils import hay_solapamiento


def crear_solicitud(jardinero, inicio, metros=50, estado="asignada"):
    """Factoría de solicitudes para los tests."""
    return SolicitudVisita.objects.create(
        nombre_cliente="Test Cliente",
        direccion="Calle Test 123",
        tipo_servicio="poda",
        metros_cuadrados=metros,
        disponibilidad=inicio,
        jardinero=jardinero,
        fecha_agendada=inicio,
        estado=estado,
    )


class SolapamientoTest(TestCase):
    def setUp(self):
        self.jardinero = Jardinero.objects.create(nombre="Juan Pérez")
        self.inicio = timezone.now().replace(minute=0, second=0, microsecond=0) + timedelta(days=1)

    def test_sin_solapamiento(self):
        """Visitas consecutivas no se solapan."""
        crear_solicitud(self.jardinero, self.inicio)                       # 10:00–11:00 (50m² → 1h)
        segunda = SolicitudVisita(
            nombre_cliente="Otro",
            direccion="Otra Calle",
            tipo_servicio="riego",
            metros_cuadrados=50,
            disponibilidad=self.inicio + timedelta(hours=1),
            jardinero=self.jardinero,
            fecha_agendada=self.inicio + timedelta(hours=1),              # 11:00–12:00
            estado="asignada",
        )
        self.assertFalse(hay_solapamiento(segunda))

    def test_solapamiento_directo(self):
        """Dos visitas en el mismo horario se detectan como solapadas."""
        crear_solicitud(self.jardinero, self.inicio)
        segunda = SolicitudVisita(
            nombre_cliente="Otro",
            direccion="Otra Calle",
            tipo_servicio="poda",
            metros_cuadrados=50,
            disponibilidad=self.inicio,
            jardinero=self.jardinero,
            fecha_agendada=self.inicio,                                    # mismo horario
            estado="asignada",
        )
        self.assertTrue(hay_solapamiento(segunda))

    def test_solapamiento_parcial(self):
        """Una visita que empieza antes de que termine otra también solapa."""
        crear_solicitud(self.jardinero, self.inicio)                       # 10:00–11:00
        segunda = SolicitudVisita(
            nombre_cliente="Otro",
            direccion="Otra Calle",
            tipo_servicio="poda",
            metros_cuadrados=50,
            disponibilidad=self.inicio + timedelta(minutes=30),
            jardinero=self.jardinero,
            fecha_agendada=self.inicio + timedelta(minutes=30),           # 10:30–11:30
            estado="asignada",
        )
        self.assertTrue(hay_solapamiento(segunda))

    def test_sin_jardinero_no_solapa(self):
        """Una solicitud sin jardinero nunca produce solapamiento."""
        solicitud = SolicitudVisita(
            nombre_cliente="Sin Jardinero",
            direccion="Calle X",
            tipo_servicio="poda",
            metros_cuadrados=50,
            disponibilidad=self.inicio,
            jardinero=None,
            fecha_agendada=self.inicio,
        )
        self.assertFalse(hay_solapamiento(solicitud))

    def test_solo_estados_activos(self):
        """Las solicitudes canceladas no bloquean el horario."""
        crear_solicitud(self.jardinero, self.inicio, estado="cancelada")
        segunda = SolicitudVisita(
            nombre_cliente="Otro",
            direccion="Otra Calle",
            tipo_servicio="poda",
            metros_cuadrados=50,
            disponibilidad=self.inicio,
            jardinero=self.jardinero,
            fecha_agendada=self.inicio,
            estado="asignada",
        )
        self.assertFalse(hay_solapamiento(segunda))


class InvarianteEstadoTest(TestCase):
    """Una solicitud asignada/confirmada nunca debe quedar sin jardinero."""

    def setUp(self):
        self.futuro = timezone.now() + timedelta(days=1)

    def test_clean_rechaza_asignada_sin_jardinero(self):
        solicitud = SolicitudVisita(
            nombre_cliente="Cliente",
            direccion="Calle 1",
            tipo_servicio="poda",
            metros_cuadrados=50,
            disponibilidad=self.futuro,
            estado="asignada",
            jardinero=None,
        )
        with self.assertRaises(ValidationError):
            solicitud.clean()

    def test_form_asignar_requiere_jardinero(self):
        """El formulario de asignación es inválido si falta el jardinero."""
        form = AsignarJardineroForm(data={"fecha_agendada": self.futuro.strftime("%Y-%m-%dT%H:%M")})
        self.assertFalse(form.is_valid())
        self.assertIn("jardinero", form.errors)
