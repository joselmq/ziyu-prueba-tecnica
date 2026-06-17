from django.core.management.base import BaseCommand, CommandError
from visitas.models import SolicitudVisita


class Command(BaseCommand):
    help = "Elimina una solicitud de visita por su ID."

    def add_arguments(self, parser):
        parser.add_argument("id", type=int, help="ID de la solicitud a eliminar")

    def handle(self, *args, **options):
        solicitud_id = options["id"]
        try:
            solicitud = SolicitudVisita.objects.get(pk=solicitud_id)
        except SolicitudVisita.DoesNotExist:
            raise CommandError(f"No existe ninguna solicitud con ID {solicitud_id}.")

        nombre = str(solicitud)
        solicitud.delete()
        self.stdout.write(self.style.SUCCESS(f'Solicitud "{nombre}" eliminada correctamente.'))
