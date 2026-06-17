# ZiYU Jardinería — Sistema de gestión de visitas

Sistema Django para gestionar el flujo completo de visitas de jardinería: solicitud del cliente, asignación por la empresa y confirmación final.

## Requisitos

- Python 3.10+
- pip

## Instalación

```bash
# 1. Clonar el repositorio
git clone <url-del-repo>
cd ziyu

# 2. Crear y activar entorno virtual
python -m venv venv

# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Aplicar migraciones
python manage.py migrate

# 5. Crear superusuario para el admin
python manage.py createsuperuser

# 6. Iniciar servidor
python manage.py runserver
```

Abre http://127.0.0.1:8000 en el navegador.

## Vistas disponibles

| URL | Descripción |
|-----|-------------|
| `/` | Formulario del cliente para solicitar visita |
| `/empresa/` | Panel de la empresa: listado + mapa + asignación |
| `/empresa/asignar/<id>/` | Asignar jardinero y fecha a una solicitud |
| `/confirmar/<token>/` | El cliente confirma su cita |
| `/admin/` | Panel de administración Django |

## Eliminar una solicitud por consola

**Opción 1 — Management command:**
```bash
python manage.py borrar_solicitud <ID>
```

**Opción 2 — shell_plus (django-extensions):**
```bash
python manage.py shell_plus
# Dentro del shell:
from visitas.models import SolicitudVisita
SolicitudVisita.objects.get(id=1).delete()
```

## Tests

```bash
python manage.py test visitas
```

## Stack

- Django 5.x + SQLite
- Bootstrap 5 (CDN)
- Leaflet.js para mapas (sin API key)
- SweetAlert2 para confirmaciones
- django-extensions para shell_plus
