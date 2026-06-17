from .models import SolicitudVisita


def hay_solapamiento(solicitud):
    """
    Devuelve True si el jardinero ya tiene una visita confirmada o asignada
    que se solapa con el horario de la solicitud recibida.

    Dos intervalos [A_inicio, A_fin) y [B_inicio, B_fin) se solapan cuando:
        A_inicio < B_fin  AND  B_inicio < A_fin
    """
    if not solicitud.jardinero or not solicitud.fecha_agendada:
        return False

    inicio = solicitud.fecha_agendada
    fin = solicitud.horario_fin()

    # Busca otras solicitudes del mismo jardinero en estados activos
    otras = SolicitudVisita.objects.filter(
        jardinero=solicitud.jardinero,
        estado__in=["asignada", "confirmada"],
        fecha_agendada__isnull=False,
    ).exclude(pk=solicitud.pk)  # excluir la misma solicitud si se está editando

    for otra in otras:
        otro_inicio = otra.fecha_agendada
        otro_fin = otra.horario_fin()
        if otro_fin and inicio < otro_fin and otro_inicio < fin:
            return True

    return False
