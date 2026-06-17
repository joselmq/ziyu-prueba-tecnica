from django.contrib import admin
from .models import Jardinero, SolicitudVisita


@admin.register(Jardinero)
class JardineroAdmin(admin.ModelAdmin):
    list_display = ["nombre", "activo"]
    list_editable = ["activo"]


@admin.register(SolicitudVisita)
class SolicitudVisitaAdmin(admin.ModelAdmin):
    list_display = ["nombre_cliente", "direccion", "tipo_servicio", "estado", "jardinero", "fecha_agendada", "creada_en"]
    list_filter = ["estado", "tipo_servicio", "jardinero"]
    search_fields = ["nombre_cliente", "direccion"]
    readonly_fields = ["token_confirmacion", "creada_en"]
