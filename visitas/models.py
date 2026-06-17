import uuid
from datetime import timedelta
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Jardinero(models.Model):
    nombre = models.CharField(max_length=100)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Jardinero"
        verbose_name_plural = "Jardineros"


class SolicitudVisita(models.Model):
    TIPO_SERVICIO = [
        ("poda", "Poda"),
        ("riego", "Riego"),
        ("limpieza", "Limpieza general"),
        ("fertilizacion", "Fertilización"),
        ("diseno", "Diseño de jardín"),
    ]

    ESTADO = [
        ("pendiente", "Pendiente"),
        ("asignada", "Asignada"),
        ("confirmada", "Confirmada"),
        ("cancelada", "Cancelada"),
    ]

    # Datos del cliente
    nombre_cliente = models.CharField("Nombre del cliente", max_length=150)
    direccion = models.CharField("Dirección", max_length=255)
    tipo_servicio = models.CharField("Tipo de servicio", max_length=20, choices=TIPO_SERVICIO)
    metros_cuadrados = models.PositiveIntegerField("Metros cuadrados", validators=[MinValueValidator(1)])
    disponibilidad = models.DateTimeField("Disponibilidad horaria del cliente")

    # Coordenadas para el mapa Leaflet (el cliente las marca al hacer clic en el mapa)
    latitud = models.FloatField(null=True, blank=True)
    longitud = models.FloatField(null=True, blank=True)

    # ForeignKey: una solicitud tiene UN jardinero (o ninguno aún).
    # Un jardinero puede tener MUCHAS solicitudes — relación uno-a-muchos.
    # PROTECT: no permitimos borrar un jardinero con visitas asociadas, para
    # no dejar solicitudes asignadas/confirmadas huérfanas (sin jardinero).
    jardinero = models.ForeignKey(
        Jardinero,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="solicitudes",
    )
    fecha_agendada = models.DateTimeField("Fecha y hora confirmada por empresa", null=True, blank=True)

    estado = models.CharField(max_length=15, choices=ESTADO, default="pendiente")

    # UUID único para que el cliente confirme su cita sin necesitar un login
    token_confirmacion = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    creada_en = models.DateTimeField(auto_now_add=True)

    def clean(self):
        """
        Regla de negocio: una solicitud asignada o confirmada SIEMPRE debe
        tener jardinero y fecha agendada. Evita el caso reportado de
        "cita confirmada sin jardinero". Se ejecuta en el admin y al llamar
        full_clean().
        """
        if self.estado in ("asignada", "confirmada"):
            if not self.jardinero:
                raise ValidationError("Una solicitud asignada o confirmada debe tener un jardinero.")
            if not self.fecha_agendada:
                raise ValidationError("Una solicitud asignada o confirmada debe tener fecha agendada.")

    def duracion_estimada_horas(self):
        """Duración estimada en horas según los metros cuadrados del jardín."""
        if self.metros_cuadrados <= 50:
            return 1
        elif self.metros_cuadrados <= 150:
            return 2
        return 3

    def horario_fin(self):
        """Fin estimado de la visita. Requiere que fecha_agendada esté asignada."""
        if self.fecha_agendada:
            return self.fecha_agendada + timedelta(hours=self.duracion_estimada_horas())
        return None

    def __str__(self):
        return f"{self.nombre_cliente} — {self.direccion} [{self.get_estado_display()}]"

    class Meta:
        verbose_name = "Solicitud de visita"
        verbose_name_plural = "Solicitudes de visita"
        ordering = ["-creada_en"]
