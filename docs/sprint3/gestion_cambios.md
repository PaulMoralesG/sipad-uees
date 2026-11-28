# Procedimiento de gestión de cambios – SIPAD

Tarea: SIPAD-109. Responsable: Christian Cela. Se usa cuando alguien pide cambiar el alcance de una historia ya comprometida en el Sprint (criterio nuevo, criterio que se retira, o una regla de negocio distinta a la del Documento Visión).

## Quién hace qué

| Paso | Quién | Qué hace |
| --- | --- | --- |
| 1. Pedir | Quien detecta el cambio (cualquier integrante) | Abre un comentario en la historia de Jira, o una tarea nueva si no existe, con el motivo y el efecto en el Sprint. |
| 2. Evaluar | Edwin Baque (Product Owner) | Dice si el cambio entra en este Sprint, se mueve al siguiente o se rechaza. Si toca el modelo de datos, Alejandro Salgado confirma que la migración es viable. |
| 3. Aprobar | Edwin decide el alcance. Paúl Morales (Scrum Master) confirma que el tablero y las fechas quedan coherentes. | Sin esa decisión no se programa el cambio. |
| 4. Registrar | Quien pidió el cambio | Deja en Jira la decisión, la fecha y la historia afectada antes de abrir la rama `feature/SIPAD-XX-...`. |
| 5. Revisar e integrar | Responsable de la implementación, Alejandro (QA) y Paúl | El responsable abre un Pull Request a `develop` y lo vincula a Jira. QA comprueba los criterios acordados y registra la evidencia. Paúl integra tras la revisión y se actualiza la tarea con el resultado. |

## Cómo se pide

En la historia de Jira, comentario con este texto:

```
Cambio de alcance
Motivo:
Qué cambia (criterio o regla):
Historias afectadas:
Impacto en la fecha:
```

Si el cambio no cabe en una historia existente, se crea una tarea en el proyecto SIPAD y se enlaza a la historia original.

## Cómo queda en Jira

- La historia original conserva el comentario con la decisión: aceptado, diferido o rechazado.
- Si se acepta, Edwin ajusta la descripción o los criterios y Paúl mueve la fecha solo si el Sprint lo permite.
- Si se rechaza, la historia sigue como estaba y nadie abre rama para ese cambio.
- El Pull Request cita la clave `SIPAD-XX` y, en la descripción, la frase «incluye el cambio de alcance registrado el DD/MM».

## Registro de cambios

| Fecha de integración | Cambio | Decisión y seguimiento |
| --- | --- | --- |
| 19/11/2026 | [SIPAD-51](https://sipad-uees.atlassian.net/browse/SIPAD-51). Tabla configurable de reglas del generador. | Se incorporó al [PR #12](https://github.com/PaulMoralesG/sipad-uees/pull/12) con la línea base de 4 horas académicas continuas, 15 minutos de pausa y 60 minutos por hora académica. QA aprobó el 18/11 y Paúl integró el 19/11. Las observaciones posteriores quedaron en [SIPAD-91](https://sipad-uees.atlassian.net/browse/SIPAD-91). |

## Regla práctica

Un cambio de alcance no se implementa por WhatsApp. Primero el comentario en Jira, después la decisión de Edwin y después el código.
