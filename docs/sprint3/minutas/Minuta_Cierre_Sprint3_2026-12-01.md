# Minuta de cierre del Sprint 3 y arranque del Sprint 4

**Proyecto:** SIPAD · Equipo Scrum 3 · Ingeniería de Software II (UEES)
**Fecha:** martes 01/12/2026
**Elabora:** Paúl Andrés Morales García (Scrum Master) · Tarea Jira: SIPAD-122
**Alcance:** resumen del Sprint 3 (21/11 al 05/12/2026), acuerdos del equipo y pasos para el Sprint 4.

## 1. Qué se logró en el Sprint 3

- **Avance:** 61 de 69 tareas finalizadas al 01/12 (67 del tablero más las subtareas SIPAD-144 y SIPAD-145). Las ocho abiertas son la documentación y la entrega (SIPAD-121, 122, 141, 145 y 88), la demo con la docente (SIPAD-140) y la importación desde Excel de la HU09 (SIPAD-31 y SIPAD-103).
- **Historias:** 11 de las 12 historias del Sprint terminadas (HU01 a HU08, HU10, HU11 y HU16). La HU09 tiene el registro manual de la demanda aprobado y la importación desde Excel en evaluación del PO (cambio CC-07).
- **Sistema en línea:** desplegado en Render (https://sipad-r58s.onrender.com) con despliegue automático desde `develop` y base PostgreSQL propia (cambio CC-04).
- **Correo:** la recuperación de contraseña y la confirmación de disponibilidad salen por la API de Brevo (PR #115, cambio CC-05). El QA verificó en Render la llegada real de ambos correos el 30/11.
- **Calidad:** 192 pruebas automatizadas aprobadas en SQLite sobre `develop` 48d25bd y 194 de 194 en PostgreSQL 18.7. Las 10 tareas de QA por historia (UT6) tienen evidencia en Jira; 9 están finalizadas y en SIPAD-103 la prueba RG-02 de importación desde Excel quedó bloqueada.
- **Gestión del proyecto:** matriz de cronograma desde Jira (SIPAD-141), matriz de calidad y métricas (SIPAD-107), matriz de riesgos v1.2 (SIPAD-108), plan de gestión de cambios con siete cambios registrados (SIPAD-109), BPMN versión 2 y wireframes de HU07 a HU20.

## 2. Revisión con el Product Owner (01/12)

Edwin Baque aceptó en Jira HU07, HU08, HU09 (con la salvedad del Excel) y HU10. Con el QA conforme de Alejandro Salgado, SIPAD-29, SIPAD-30 y SIPAD-32 pasaron a Finalizada. La demo del incremento con la docente se presenta en la tutoría del **sábado 05/12/2026** (SIPAD-140).

## 3. Retrospectiva (viernes 27/11) y acuerdos de trabajo (30/11)

En la retrospectiva el equipo acordó **avanzar juntos con las actividades pendientes y cumplir cada tarea en su fecha**. El 30/11, por las demoras de 3 a 4 días entre una observación de QA y su corrección, ese compromiso se concretó en acuerdos de trabajo:

1. Las observaciones de QA se atienden el mismo día o al siguiente.
2. Si pasa ese plazo o el ajuste es pequeño, el QA puede corregir directamente y lo deja comentado en el Pull Request y en Jira.
3. Si el ajuste cambia el alcance, se consulta con el Product Owner.
4. Si una tarea no avanza en el día, se reasigna con aviso previo al QA y registro en Jira (aplicado el 30/11 con SIPAD-80, 84 y 120, cambio CC-06).

## 4. Pendientes que pasan al Sprint 4

- Decisión del PO sobre la importación desde Excel de la HU09 (CC-07) y, si pasa al Sprint 4, su prueba RG-02.
- Ampliación documentada por QA en SIPAD-120: materias distintas que comparten código y nivel.
- Mejoras de la pantalla de reglas que no entraron (prioridad por regla y guardado masivo, PR #114).
- Mejoras de interfaz observadas el 30/11 (tarjeta Reportes, confirmación propia al eliminar, formulario de reglas más guiado, período activo preseleccionado y jornadas con franjas en los datos de ejemplo), como trabajo futuro aprobado por el PO.
- Confirmar la revocación de la base externa antigua (riesgo R08) y exportar los datos de Render antes del 28/12/2026 (R17).

## 5. Próximos pasos

- **02/12:** integrar `develop` en `main` y subir la entrega del Sprint 3 a Blackboard (SIPAD-88), dos días antes del límite del 04/12.
- **05/12:** demo del incremento con la docente en la tutoría.
- **Sprint 4 (05/12 al 12/12):** HU12 (ajuste manual), HU13 (aprobar y publicar) y HU14 (consultar mi horario), pruebas integrales (SIPAD-110, primer avance ya publicado por QA) e integración documental final (SIPAD-111).
- Las tareas del Sprint 4 sin avance se liberaron el 01/12: quien termine sus tareas puede tomarlas con autorización del PO y del QA, en su propia rama y con el Pull Request en borrador hasta cerrar el Sprint 3.
