# Registro de uso de IA — Parte B

**Herramienta utilizada:** Claude Code (claude-sonnet-4-6) con supervisión directa del candidato.

---

## Prompts relevantes

| Prompt usado | Para qué lo usé | Qué hice con el resultado |
|---|---|---|
| "Planifiquemos el proyecto primero: lee la prueba técnica y propón arquitectura, modelos y orden de construcción" | Definir la estructura del proyecto antes de escribir código | Revisé el plan, elegí incluir los 3 extras opcionales y aprobé el orden de construcción propuesto |
| "Escribe el modelo SolicitudVisita con estados, token UUID y método duracion_estimada_horas" | Generar el modelo central con la lógica de duración | Lo revisé y mantuve el diseño porque el método de duración por m² era la forma más simple y defendible |
| "Escribe la función hay_solapamiento en utils.py" | Implementar la lógica de anti-solapamiento de horarios | Revisé la condición de intervalos `A_inicio < B_fin AND B_inicio < A_fin` y la validé manualmente antes de aceptarla |
| "Escribe los 5 tests de solapamiento" | Generar los tests automatizados | Los revisé caso por caso para asegurarme de entender qué verifica cada uno |
| "Escribe el template empresa_solicitudes.html con Leaflet" | Crear la vista del mapa con marcadores dinámicos | Acepté la estructura pero entiendo el JS: itera `puntos`, crea markers y ajusta bounds |

---

## Qué generó la IA y qué aporté yo

**Generado por la IA:** estructura de archivos, código de los modelos, vistas, templates HTML, lógica de solapamiento, tests, RESPUESTAS.md.

**Mi aporte directo:**
- Elegí el stack (SQLite sobre PostgreSQL para simplicidad, FBV sobre CBV para explicabilidad en la defensa oral)
- Decidí incluir los 3 extras opcionales (estados, solapamiento, tests) por criterio de completitud
- Rechacé la primera versión del template de confirmación que usaba `fetch()` para el POST asíncrono — lo simplifiqué a un `<form>` estándar porque es más claro de explicar y menos código
- Revisé y aprobé cada archivo antes de guardarlo

---

## Algo que la IA propuso y rechacé

La IA propuso implementar la confirmación del cliente con una llamada `fetch()` asíncrona al endpoint, manteniendo la página sin recargar. Lo rechacé porque:
1. Añade JS innecesario que tendría que defender en la entrevista
2. El `<form method="post">` estándar con redirect hace lo mismo con menos código
3. Django ya maneja bien el patrón POST-redirect-GET con `messages`

---

## Reflexión sobre el uso de IA

Usé la IA como asistente de velocidad: me permitió construir la estructura completa del proyecto en menos tiempo del que hubiera necesitado solo. Sin embargo, revisé cada bloque de código generado para entender qué hace y por qué, sabiendo que tendría que defenderlo en vivo. El criterio de qué construir, en qué orden y qué simplificar fueron decisiones mías.
