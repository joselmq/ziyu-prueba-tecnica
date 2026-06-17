from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import JsonResponse

from .models import SolicitudVisita, Jardinero
from .forms import SolicitudVisitaForm, AsignarJardineroForm
from .utils import hay_solapamiento


def solicitar_visita(request):
    """Vista del cliente: formulario para pedir una visita."""
    if request.method == "POST":
        form = SolicitudVisitaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "¡Solicitud enviada! La empresa se pondrá en contacto contigo.")
            return redirect("solicitar_visita")
    else:
        form = SolicitudVisitaForm()

    return render(request, "visitas/solicitar_visita.html", {"form": form})


def empresa_solicitudes(request):
    """Vista de la empresa: lista de solicitudes con mapa."""
    solicitudes = SolicitudVisita.objects.select_related("jardinero").all()

    # Puntos para el mapa: solo solicitudes con coordenadas
    puntos_mapa = [
        {
            "id": s.id,
            "lat": s.latitud,
            "lng": s.longitud,
            "cliente": s.nombre_cliente,
            "direccion": s.direccion,
            "estado": s.get_estado_display(),
        }
        for s in solicitudes
        if s.latitud and s.longitud
    ]

    return render(request, "visitas/empresa_solicitudes.html", {
        "solicitudes": solicitudes,
        "puntos_mapa": puntos_mapa,
    })


def asignar_jardinero(request, pk):
    """Asigna un jardinero y hora a una solicitud, con validación de solapamiento."""
    solicitud = get_object_or_404(SolicitudVisita, pk=pk)

    if request.method == "POST":
        form = AsignarJardineroForm(request.POST, instance=solicitud)
        if form.is_valid():
            solicitud_tentativa = form.save(commit=False)

            # Verificar que el jardinero no tenga otro trabajo solapado
            if hay_solapamiento(solicitud_tentativa):
                messages.error(
                    request,
                    f"{solicitud_tentativa.jardinero} ya tiene una visita en ese horario. Elige otro horario o jardinero.",
                )
            else:
                solicitud_tentativa.estado = "asignada"
                solicitud_tentativa.save()
                messages.success(request, "Jardinero asignado correctamente.")
                return redirect("empresa_solicitudes")
    else:
        form = AsignarJardineroForm(instance=solicitud)

    return render(request, "visitas/asignar_jardinero.html", {"form": form, "solicitud": solicitud})


def confirmar_visita(request, token):
    """El cliente accede con su token y confirma la cita."""
    solicitud = get_object_or_404(SolicitudVisita, token_confirmacion=token)

    if request.method == "POST":
        if solicitud.estado == "asignada":
            solicitud.estado = "confirmada"
            solicitud.save()
            messages.success(request, "¡Cita confirmada! Te esperamos.")
        return redirect("confirmar_visita", token=token)

    return render(request, "visitas/confirmar_visita.html", {"solicitud": solicitud})
