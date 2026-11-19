# Minuta de cierre del Sprint 2 y arranque del Sprint 3

**Proyecto:** SIPAD · Equipo Scrum 3 · Ingeniería de Software II (UEES)
**Fecha:** jueves 19/11/2026
**Elabora:** Paúl Andrés Morales García (Scrum Master)
**Alcance:** resumen corto del cierre del Sprint 2 y pautas para avanzar más rápido en los Sprints 3 y 4.

## 1. Qué se logró en el Sprint 2

- 25 de 26 tareas finalizadas. Queda abierta SIPAD-49 (plan de pruebas de QA), que vence el 20/11/2026.
- Base de datos como modelos y migraciones de Django (PR #12), con las reglas base confirmadas por el PO: 4 horas académicas continuas, pausa mínima de 15 minutos y hora académica de 60 minutos.
- Diccionario de datos (PR #40), Acta de Constitución y Documento Visión actualizados e integrados a `develop` (PR #44 y #45).
- Flujo de estados del horario aprobado funcionalmente por el PO (SIPAD-53): Borrador → En revisión → Aprobado → Publicado, con rechazo que devuelve a Borrador como nueva versión.
- Alcance del MVP definido por el PO: HU01 a HU14 y HU16. HU15 y HU17 a HU20 quedan como historias secundarias, sin fecha en ningún Sprint.

## 2. Qué viene

| Sprint | Fechas | Enfoque |
|---|---|---|
| Sprint 3 | 21/11 al 05/12/2026 (entrega en Blackboard el 04/12) | Catálogos, carga de demanda y primera versión del motor de horarios; matriz de calidad, riesgos y gestión de cambios. |
| Sprint 4 | Hasta el 12/12/2026 (entrega formal del MVP el 13/12) | Ajuste manual, aprobación y publicación, consulta del horario, pruebas integrales y exposición final. |

Pendientes que pasan al Sprint 3:

- Revisión técnica del motor que dejó el PO como condición en SIPAD-53: que genere siempre en Borrador y que las versiones sean consistentes con SIPAD-54. Queda como criterio de aceptación de SIPAD-100 y SIPAD-126.
- Observaciones de QA sobre el PR #12 (SIPAD-91): comprobar las variables `SIPAD_DB_*`, detener `ejecutar.bat` ante errores y limpiar la documentación.
- Nuevas tareas para cubrir el MVP: SIPAD-134 (pantallas de HU02) y SIPAD-135 (API de reglas de asignación, HU16).

## 3. Recomendaciones para avanzar rápido

1. **Cerrar las definiciones con el PO antes de desarrollar.** Varios cambios del Sprint 2 (quién publica, versiones, reglas) llegaron tarde y obligaron a rehacer documentos. Si algo no está claro, se pregunta al empezar la tarea, no al terminarla.
2. **Un solo Pull Request por tarea, pequeño y a tiempo.** Evita PR repetidos o cerrados sin integrar. Abrirlo temprano, con la clave de Jira en la rama, en el título y en cada commit.
3. **No crear esquemas ni scripts paralelos.** El modelo de Django es la única fuente de las tablas. Los scripts SQL no se ejecutan sobre la base compartida.
4. **Comentar en Jira el mismo día** con el enlace del PR, para que QA y el PO vean el avance sin preguntar.
5. **QA revisa mientras se desarrolla.** Entregar a QA al menos dos días antes de la fecha límite de cada tarea.
6. **Mantener lo secundario fuera.** HU15 y HU17 a HU20 solo se retoman si el MVP queda terminado antes; la primera candidata es HU19.

## 4. Próximos pasos

- 20/11: SIPAD-49 — plan de pruebas con el veredicto de QA de cada tarea del Sprint 2.
- 21/11: planificación del Sprint 3 (fechas, estimaciones y colaboradores) y reporte al profesor.
- Hasta el 22/11, 21:59: entrega del Sprint 2 en Blackboard.
