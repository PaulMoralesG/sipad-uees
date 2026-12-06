# Modelo BPMN – versión 2 (Sprint 3)

Actualización del modelo de `docs/sprint2/proceso_negocio/bpmn_planificacion.drawio` según las reglas del PO y el material de BPMN de la semana 5. Tarea Jira: SIPAD-121.

- Archivos: `bpmn_planificacion_v2.svg` (vectorial) y `bpmn_planificacion_v2.png` (imagen para el documento). El modelo se dibujó directamente como SVG; no se genera un archivo `.drawio` editable en esta versión.

## Cambios respecto a la versión 1

- Pool con nombre del proceso (planificación académica) y carriles Docente, Coordinador académico, SIPAD y Director de carrera.
- El Director **aprueba** y el Coordinador **publica**; luego SIPAD notifica por correo.
- Si el Director rechaza, se registran observaciones y el horario vuelve a Borrador como nueva versión.
- Estados del horario anotados: Borrador → En revisión → Aprobado → Publicado.
- Tareas de SIPAD como tareas de servicio; tareas de personas como tareas de usuario; correos como eventos de mensaje.
- Reglas de la generación anotadas: máximo 4 horas académicas continuas, pausa mínima de 15 min y choques contra horarios Aprobados y Publicados.
