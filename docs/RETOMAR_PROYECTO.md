# Cómo retomar SIPAD

Guía de continuidad para quien vuelva a este proyecto (por ejemplo, para mejorarlo o llevarlo a un trabajo de titulación). Estado al **12/12/2026**, tras la sustentación final de Ingeniería de Software II.

## 1. Estado final

- El MVP está entregado con el ciclo completo: demanda, propuesta de horario sin choques, ajuste manual, revisión y aprobación del Director, publicación y consulta por docentes y estudiantes. Hay cinco perfiles: Administrador, Coordinación, Director, Docente y Estudiante.
- Los cuatro sprints están cerrados en Jira. El Sprint 4 (05/12 a 11/12/2026) terminó con sus 26 tareas finalizadas.
- Las pruebas automatizadas pasan y las pruebas integrales del flujo completo se hicieron en Render (informe en [`docs/sprint4/pruebas_integrales.md`](sprint4/pruebas_integrales.md)).
- La docente revisa el sistema en Render durante la semana siguiente a la sustentación y puede dejar observaciones.

## 2. Enlaces

| Recurso | Enlace |
| --- | --- |
| Repositorio | https://github.com/PaulMoralesG/sipad-uees |
| Sistema desplegado | https://sipad-r58s.onrender.com |
| Tablero y backlog (Jira) | https://sipad-uees.atlassian.net/jira/software/projects/SIPAD/boards/1 |

## 3. Ramas y forma de trabajo

- `develop` es la rama de integración y la que despliega Render. `main` guarda la versión entregada.
- Ambas están protegidas: los cambios entran por Pull Request con una aprobación. En el equipo, la revisión de calidad era de Alejandro Salgado y el merge lo hacía el Scrum Master (Paúl Morales). El dueño del repositorio puede omitir la regla como administrador.
- Cada integración deja constancia en el PR y en la historia de Jira. Las reglas de Git están en [`CONTRIBUTING.md`](../CONTRIBUTING.md).

## 4. Dónde está cada cosa

| Qué | Dónde |
| --- | --- |
| Documento Visión final (Sprint 4) | [`docs/sprint4/documento_vision/`](sprint4/documento_vision/) |
| Informe, Acta de Constitución, matrices de cronograma, riesgo y calidad, control de cambios | [`docs/sprint4/entrega/`](sprint4/entrega/) |
| Manual de usuario por perfil | [`docs/sprint4/manual/`](sprint4/manual/) |
| Minutas (arranque, ensayo y retrospectiva) | [`docs/sprint4/minutas/`](sprint4/minutas/) |
| QA e informe de pruebas | [`docs/sprint4/qa/`](sprint4/qa/) y [`docs/sprint4/pruebas_integrales.md`](sprint4/pruebas_integrales.md) |
| Diagramas (clases, entidad-relación, casos de uso, BPMN) | [`docs/sprint2/diagramas/`](sprint2/diagramas/) y [`docs/examen_parcial_1/03_DrawIO_Diagramas/`](examen_parcial_1/03_DrawIO_Diagramas/) |
| Generador de diagramas | [`tools/diagramas/`](../tools/diagramas/) |
| Scripts que generaron los documentos | [`tools/documentos/`](../tools/documentos/) y [`tools/manual/`](../tools/manual/) |

Los scripts de `tools/documentos` y `tools/manual` son de referencia: se usaron en una sesión de trabajo con rutas temporales, necesitan sus librerías de Word y LibreOffice, y hay que ajustar las rutas antes de ejecutarlos. Los documentos ya generados están en `docs/`.

## 5. Despliegue en Render: puntos a vigilar

- La base PostgreSQL del plan gratuito **vence el 28/12/2026** según el panel de Render (verificado el 30/11/2026). Al vencer queda inaccesible y Render da unos días para ampliar el plan. Antes de esa fecha hay que subir de plan o crear una base nueva y volver a cargar los datos. El servicio web también se suspende tras 15 minutos sin visitas y tarda cerca de un minuto en despertar.
- Las claves y variables (`SIPAD_SECRET_KEY`, `DJANGO_SUPERUSER_*`, claves de correo) se configuran en el panel de Render. **No están en el repositorio** y no deben subirse.
- Para la demostración se crearon cuentas demo por perfil (`demo.*`). Sus contraseñas no están aquí. Cuando termine la revisión de la docente, hay que desactivarlas.

## 6. Mejoras pendientes (backlog)

- Carga de demanda desde Excel (SIPAD-151). Hoy la demanda se carga a mano.
- Alcance del Director por carrera (SIPAD-154). Hoy puede ver la demanda y generar propuestas de carreras que no tiene asignadas; aprobar y rechazar sí se limita a las suyas. Fue una decisión del Product Owner del 09/12.
- Bitácora de auditoría con pantalla propia, fuera del administrador de Django.
- Historias que el Product Owner dejó fuera del MVP: HU15 y HU17 a HU20 (SIPAD-38 a 42).

## 7. Si se lleva a un trabajo de titulación (sugerencias)

- Definir una pregunta de investigación medible, por ejemplo cuánto baja el tiempo de armado de horarios y cuántos choques se evitan frente al proceso manual.
- Probar con usuarios reales de una carrera y registrar los resultados.
- Conservar este repositorio y el Documento Visión como base metodológica.

## 8. Cómo retomarlo en una conversación nueva

1. Clona el repositorio y abre la rama `develop` (o `main` para la versión entregada).
2. Lee este archivo, el [`README.md`](../README.md) y [`docs/sprint4/README.md`](sprint4/README.md).
3. Revisa el backlog en Jira para ver lo pendiente.
4. Indica el objetivo (mejora, titulación, corrección) y las reglas de trabajo de la sección 3.
