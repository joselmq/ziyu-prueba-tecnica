# Parte A — Cuestionario técnico y de lógica

---

## A.1 Lógica y resolución de problemas

### 1. Detección de solicitudes duplicadas (mismo cliente y misma dirección)

Usaría un diccionario (hash map) donde la clave es la tupla `(nombre_cliente, dirección)`. Recorro la lista una vez: si la clave ya existe en el diccionario, la solicitud actual es un duplicado; si no, la agrego.

```python
vistos = {}
duplicados = []

for solicitud in solicitudes:
    clave = (solicitud.nombre_cliente, solicitud.direccion)
    if clave in vistos:
        duplicados.append(solicitud)
    else:
        vistos[clave] = solicitud
```

**Costo:** O(n) en tiempo (recorro la lista una vez) y O(n) en espacio (el diccionario puede crecer hasta n entradas). Es la solución óptima para este problema.

---

### 2. Diagnóstico: cita confirmada aparece sin jardinero asignado

1. **Reproducir el caso:** buscar en el admin una cita en estado "confirmada" que no tenga jardinero. Verificar si el `jardinero_id` en la BD es NULL.
2. **Revisar el flujo de confirmación:** ¿es posible que el cliente confirme antes de que la empresa asigne? El modelo permite `jardinero = null`, así que si el estado no se valida correctamente, puede quedar confirmada sin jardinero.
3. **Revisar la vista de asignación:** ¿hay una ruta donde se cambia el estado a "confirmada" sin pasar por la asignación del jardinero?
4. **Revisar condiciones de carrera:** si dos peticiones llegan casi al mismo tiempo (empresa asigna, cliente confirma), ¿hay una transacción que garantice consistencia?
5. **Revisar migraciones antiguas:** ¿hubo algún cambio en el modelo que movió datos sin actualizar el jardinero?
6. **Agregar validación:** en la vista de confirmación, verificar que `solicitud.jardinero is not None` antes de permitir el cambio de estado.

---

### 3. Validación en frontend vs. backend

**Frontend:** valida antes de enviar el formulario, en el navegador del usuario. Mejora la experiencia (respuesta inmediata, sin esperar al servidor) pero **no es segura**: cualquier persona puede modificar el JavaScript, deshabilitar la validación o enviar una petición directamente a la API sin pasar por el formulario.

**Backend:** valida en el servidor, después de recibir los datos. Es la validación **real y obligatoria**, porque el servidor controla el dato antes de guardarlo o procesarlo.

**Por qué no basta con uno solo:**
- Solo frontend: cualquier usuario malintencionado o simplemente con un error de red puede enviar datos inválidos y romper la integridad de la base de datos.
- Solo backend: funciona correctamente, pero la experiencia de usuario es mala (hay que enviar el formulario para saber que faltó un campo).

La buena práctica es tener **ambas**: frontend para UX, backend como garantía de seguridad e integridad.

---

## A.2 Técnicas (Django / Python / web)

### 1. ForeignKey vs. ManyToManyField en Django

**ForeignKey:** relación de uno-a-muchos. Un registro del modelo A pertenece a exactamente un registro del modelo B.

*Ejemplo en jardinería:* Una `SolicitudVisita` tiene un único `Jardinero` asignado. Un jardinero puede tener muchas solicitudes, pero cada solicitud pertenece a uno solo.

```python
class SolicitudVisita(models.Model):
    jardinero = models.ForeignKey(Jardinero, on_delete=models.SET_NULL, null=True)
```

**ManyToManyField:** relación de muchos-a-muchos. Un registro del modelo A puede relacionarse con varios del modelo B y viceversa.

*Ejemplo en jardinería:* Un `Jardinero` puede tener muchas `Habilidades` (poda, riego, diseño), y una `Habilidad` puede pertenecer a muchos jardineros.

```python
class Jardinero(models.Model):
    habilidades = models.ManyToManyField('Habilidad')
```

---

### 2. Migraciones en Django

Una migración es un archivo Python generado por Django que traduce los cambios en los modelos (agregar un campo, renombrar una tabla, etc.) en instrucciones SQL que modifican la base de datos.

**Problema que resuelve:** permite versionar el esquema de la base de datos junto al código. Sin migraciones, cada desarrollador tendría que alterar la BD manualmente y de forma inconsistente.

**Si modifico un modelo y no creo la migración:** el código asume que el campo existe en la BD, pero la BD no lo tiene. Cualquier consulta que involucre ese campo lanzará un error (`OperationalError: no such column`). La base de datos y el modelo quedan desincronizados.

---

### 3. Patrón MTV de Django

| Capa | Archivo típico | Responsabilidad |
|------|---------------|-----------------|
| **Model** | `models.py` | Define la estructura de datos y la lógica de negocio. Se comunica con la base de datos. |
| **Template** | `templates/*.html` | Presenta los datos al usuario. Solo lógica de presentación (loops, condicionales de HTML). |
| **View** | `views.py` | Recibe la petición HTTP, consulta el modelo con los datos necesarios y retorna la respuesta correcta (normalmente renderizando un template). |

El equivalente en MVC clásico sería: Model→Model, View→Template, Controller→View.

---

### 4. requirements.txt y el venv

**`requirements.txt`:** lista las dependencias exactas del proyecto (`pip freeze > requirements.txt`). Permite que cualquier persona instale exactamente las mismas versiones con `pip install -r requirements.txt`.

**Por qué no subir el venv al repositorio:**
- El venv contiene binarios compilados para el sistema operativo del desarrollador: en Windows genera `.exe`, en Linux no hay `.exe`. Si otra persona clona el repo en otro SO, el venv no funciona.
- Pesa cientos de MB innecesariamente.
- El `requirements.txt` es suficiente: con él, `pip install` recrea el entorno en cualquier máquina correctamente.

---

### 5. Problema N+1 (consulta dentro de un bucle)

Es el clásico **problema N+1**: si tengo N solicitudes y para cada una hago una consulta para obtener el jardinero, ejecuto N+1 consultas en total (1 para traer las solicitudes + N para traer cada jardinero).

```python
# Malo: hace una consulta por cada solicitud
for s in SolicitudVisita.objects.all():
    print(s.jardinero.nombre)  # query extra aquí
```

**Solución:** usar `select_related` (para ForeignKey/OneToOne) o `prefetch_related` (para ManyToMany). Esto le indica a Django que traiga los datos relacionados en una sola query con un JOIN.

```python
# Bueno: una sola query con JOIN
for s in SolicitudVisita.objects.select_related('jardinero').all():
    print(s.jardinero.nombre)
```

---

## A.3 Criterio y buenas prácticas

### 1. Priorización con 2 horas

Entregaría en este orden:

1. **Modelo + migraciones** (base de todo, sin esto nada funciona)
2. **Admin de Django** (registrar los modelos tarda 5 minutos y ya da visibilidad de datos)
3. **Formulario del cliente** (requerimiento central: sin solicitudes no hay nada que gestionar)
4. **Vista de la empresa** con asignación de jardinero (el flujo de negocio principal)
5. **Link de confirmación del cliente** (cierra el flujo)

Dejaría para después: el mapa, los extras (anti-solapamiento, tests), y pulir el CSS.

**Justificación:** priorizo el flujo de negocio completo (solicitar → asignar → confirmar) aunque sea sin estilo, antes que una sola parte muy pulida que no demuestre el ciclo completo.

---

### 2. README mínimo

```
1. Requisitos previos (Python 3.x, pip)
2. Cómo instalar (clonar, crear venv, pip install -r requirements.txt)
3. Cómo correr las migraciones (python manage.py migrate)
4. Cómo crear el superusuario (python manage.py createsuperuser)
5. Cómo levantar el servidor (python manage.py runserver)
6. URL del proyecto y descripción de cada sección
7. Cómo correr los tests
```

Sin esos 7 puntos, alguien siempre tendrá que preguntarte algo.
