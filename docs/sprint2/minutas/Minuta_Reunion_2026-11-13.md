# Minuta de reunión del equipo – Sprint 2

**Proyecto:** SIPAD · Equipo Scrum 3 · Ingeniería de Software II (UEES)
**Fecha y hora:** viernes 13/11/2026, 20:00
**Modalidad:** virtual
**Conduce:** Paúl Andrés Morales García (Scrum Master)

## Asistencia

| Integrante | Rol | Asistió |
|---|---|---|
| Paúl Andrés Morales García | Scrum Master | Sí |
| Edwin Xavier Baque Gutiérrez | Product Owner | Sí |
| Alejandro Salgado Gaspar | QA | No (diligencia personal; la reunión se grabó y se le compartió el enlace) |
| Christian Cela Figueroa | Backend | Sí |
| Cristian David Mejía Guillen | Frontend | Sí |
| Steven Montenegro Montenegro Torres | Frontend | Sí |
| Wilson Fidel Muñoz Recalde | Backend | Sí |

## Orden del día

1. Bienvenida y asistencia.
2. Estado del Sprint 2.
3. Observaciones encontradas.
4. Decisiones del Product Owner.
5. Retrospectiva del Sprint 2.
6. Organización del Examen Parcial I (sábado 14/11/2026, 10:00).
7. Acuerdos y cierre.

## 1. Estado del Sprint 2 (corte 13/11/2026)

- 12 de 22 tareas finalizadas (55 %): HU01–HU06, casos de uso, BPMN, diagrama de clases, entidad-relación, guía de estilo y calendario.
- En revisión: SIPAD-45 Acta de Constitución (PR #26), SIPAD-50 scripts de base de datos (PR #12) y SIPAD-51 tabla de reglas (PR #15).
- En curso: SIPAD-49 plan de pruebas y revisión de PR.
- Por hacer: SIPAD-52, SIPAD-53, SIPAD-54, SIPAD-55 (18/11/2026) y SIPAD-47 (20/11/2026).
- GitHub: 17 Pull Requests integrados a develop; Documento Visión de los Sprints 1 y 2 en `docs/sprint2/`.

## 2. Observaciones encontradas

| N.º | Observación | Responsable | Fecha |
|---|---|---|---|
| 1 | PR #12 y #15 con cambios solicitados por QA | Wilson | 18/11/2026 |
| 2 | Tareas pendientes SIPAD-52, 53, 54, 55 y 47 sin avance visible: indicar estado y bloqueos | David, Steven, Wilson | 18 y 20/11/2026 |
| 3 | Wireframes web de HU01 y HU02 en develop son capturas combinadas: reemplazar por la exportación del tablero completo | Christian | Inicio del Sprint 3 |
| 4 | Falta el archivo editable `.bmpr` de Balsamiq en `docs/examen_parcial_1/` | Paúl | 14/11/2026 |
| 5 | Título y plantilla completa en los Pull Requests (formato «SIPAD-XX descripción») | Todos | Desde hoy |
| 6 | Descripción del PR y comentario en Jira el mismo día de la entrega | Todos | Desde hoy |
| 7 | Unificar fechas: fin del Sprint 2 (Jira 22/11, documentos 21/11) y del Sprint 3 (Blackboard 04/12, documentos 05/12) | Edwin | 14/11/2026 |
| 8 | Decidir el máximo de horas continuas por docente y el tratamiento de las pausas (SIPAD-51); el valor 4 de los scripts era un ejemplo | Edwin (PO) | 14/11/2026 |
| 9 | Subir el Documento Visión corregido a Blackboard (Examen parcial I) y pasar SIPAD-56 a En curso en Jira | Paúl | 14/11/2026, antes de las 10:00 |
| 10 | SIPAD-49 (plan de pruebas y revisión de PR) sigue en curso hasta cerrar la revisión de QA de los PR #12 y #15 | Alejandro | Tras las correcciones de Wilson |

## 3. Decisiones del Product Owner

- El director de carrera aprueba y publica el horario solo cuando todas las clases están asignadas y no existen cruces de docente, aula o paralelo. Si quedan clases pendientes, el horario se mantiene como borrador y el sistema muestra cuáles faltan por asignar (aplica a SIPAD-53).
- Pendiente de decisión: máximo de horas continuas por docente y tratamiento de las pausas (SIPAD-51, observación 8).
- El Sprint 4 se desarrolla del 05/12/2026 al 12/12/2026, con revisión y entrega final el 12/12/2026.

## 4. Retrospectiva del Sprint 2

| Qué salió bien | Qué mejorar | Qué cambiamos para el Sprint 3 |
|---|---|---|
| Diseño completo y aprobado por QA antes del examen (HU01–HU06, casos de uso, BPMN, diagramas)<br>Revisión obligatoria de QA en GitHub funcionando | Entregas el mismo día del límite<br>Tareas técnicas sin avance visible (SIPAD-47, 52, 53, 55)<br>PR #12 y #15 sin respuesta a QA | Primer PR a los 2 días de recibir la tarea<br>Respuesta a QA y al PO en 24 horas<br>Entrega interna un día antes<br>Campo «Colaboradores» en Jira |

## 5. Examen Parcial I (14/11/2026, 10:00)

- Exposición de 20 minutos con la presentación y los entregables de `docs/examen_parcial_1/`.
- El Documento Visión se entrega en PDF en Blackboard antes de las 10:00 del 14/11/2026.
- Resultado (registrado el 15/11/2026): el Documento Visión corregido se subió a Blackboard el 14/11/2026 y todos los integrantes presentaron las láminas asignadas en la tutoría.
- Reparto de láminas (según la presentación, 20 minutos):

| Bloque | Presenta | Min. |
|---|---|---|
| 1. Qué hicimos y cómo trabajamos | Paúl Morales y Edwin Baque | 3 |
| 2. Guía de estilo | Steven Montenegro | 1 |
| 2. Wireframes HU01 y HU02 | Christian Cela | 2 |
| 2. Wireframes HU03 y HU04 | David Mejía | 2 |
| 2. Wireframes HU05 y calendario | Steven Montenegro | 2 |
| 2. Wireframe HU06 | Edwin Baque | 2 |
| 3. Casos de uso | Wilson Muñoz | 2 |
| 3. Proceso de negocio (BPMN) | Christian Cela | 1 |
| 3. Modelo de dominio, diagrama de clases y entidad-relación | Alejandro Salgado | 4 |
| 4. Cierre y preguntas | Paúl Morales | 1 |

## 6. Acuerdos

| N.º | Acuerdo | Responsable | Fecha |
|---|---|---|---|
| 1 | Registrar el campo «Colaboradores» en cada tarea de Jira desde el Sprint 3 (trabajo en pareja) | Todos | Sprint 3 |
| 2 | Completar la descripción del PR y el comentario en Jira el mismo día de la entrega | Todos | Permanente |
| 3 | Entregas internas un día antes del límite para dar tiempo a la revisión de QA | Todos | Permanente |
| 4 | Exportar los wireframes del tablero completo de Balsamiq, con la convención de nombres | Frontend | Permanente |
| 5 | Wilson corrige los PR #12 y #15 después de la exposición y avisa en Jira para la revisión de QA | Wilson, Alejandro | Tras el 14/11/2026 |

## Cierre

Se cierra la reunión a las ____ horas.

Elaborada por: Paúl Andrés Morales García, Scrum Master.
