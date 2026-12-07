# Minuta de arranque del Sprint 4

**Proyecto:** SIPAD · Equipo Scrum 3 · Ingeniería de Software II (UEES)
**Fecha:** sábado 05/12/2026 (estado actualizado al 06/12)
**Elabora:** Paúl Andrés Morales García (Scrum Master) · Tarea Jira: SIPAD-111
**Alcance:** cierre del Sprint 3 en Jira, tutoría del 05/12, organización del Sprint 4 y pendientes con el Product Owner. Continúa la [minuta del 01/12](../../sprint3/minutas/Minuta_Cierre_Sprint3_2026-12-01.md).

## 1. Cierre del Sprint 3

- El Sprint 3 se cerró en Jira el 05/12 y el mismo día se abrió el Sprint 4, con cierre el viernes 11/12.
- El Sprint 3 se integra en `main` mediante el PR #122: `develop` hasta el PR #118 (02/12), que es lo último del Sprint 3. Antes de integrar se comprobó la suite completa (194 pruebas aprobadas y 2 omisiones esperadas) y que no hay migraciones pendientes.
- Quedan fuera del Sprint, en el backlog, las épicas y las historias secundarias HU15, HU17, HU18, HU19 y HU20, según el alcance del MVP definido por el PO.

## 2. Tutoría del 05/12

- La docente impartió la clase de experiencia de usuario (UX) e interfaz (UI).
- La demo del incremento no se realizó en esa sesión.
- A partir de esa clase se revisó SIPAD en Render pantalla por pantalla y se crearon tres tareas del Sprint 4: SIPAD-147 (confirmación en las acciones que cambian datos o estados), SIPAD-148 (accesibilidad base de las pantallas) y SIPAD-149 (datos de demostración y estado vacío del ajuste de horario).

## 3. Organización del Sprint 4

| Integrante | Tareas | Fecha |
|---|---|---|
| Wilson Muñoz | SIPAD-126 (HU13, flujo de estados) y SIPAD-129 (HU14, consulta del horario publicado) | 07/12 |
| Edwin Baque | SIPAD-31 (HU09, cargar demanda académica), en revisión | 07/12 |
| Steven Montenegro | SIPAD-146 (revisión visual móvil de HU12, HU13 y HU14) | 07/12 |
| Cristian Mejía | SIPAD-124, 127 y 130 (pantallas de HU12, HU13 y HU14) | 08/12 |
| Alejandro Salgado | SIPAD-125, 128 y 131 (QA de HU12, HU13 y HU14) y SIPAD-110 (pruebas integrales) | 09/12 |
| Paúl Morales | SIPAD-147, 148 y 149 (mejoras de UX), SIPAD-111 (documentación final), SIPAD-112 (exposición) y SIPAD-89 (entrega en Blackboard) | 08/12 al 11/12 |

Cambios registrados en Jira el 05/12:

- SIPAD-126 y SIPAD-129 pasan a Wilson Muñoz para avanzar en paralelo y llegar al 07/12. Christian Cela queda como colaborador y su avance se integra en el mismo trabajo.
- SIPAD-146 se reprograma al 07/12 para dar un plazo concreto.
- Se mantiene la regla automática de Jira que avisa por correo cada día a las 08:00 de las tareas del Sprint que vencen en cuatro días o menos.

## 4. Estado de los Pull Request al 06/12

- **PR #117** (SIPAD-124, pantalla de ajuste manual): aprobado por QA e integrado en `develop` el 05/12; desplegado en Render.
- **PR #119** (SIPAD-130, Mi horario) y **PR #120** (SIPAD-127, aprobar y publicar): en borrador, con commits nuevos del 06/12; quedan por revalidar en QA. Dependen de SIPAD-129 y SIPAD-126.
- **PR #121** (SIPAD-110, correcciones del QA integral por perfiles): pendiente de la revisión de QA.
- **PR #116** (SIPAD-110, avance de las pruebas integrales): en borrador.
- `develop` (commit 66f84cc) pasa las 211 pruebas automatizadas, con 2 omisiones esperadas.

## 5. Decisiones pendientes del Product Owner

1. HU12: qué hacer cuando un ajuste manual mueve una clase fuera de la disponibilidad del docente (observación de QA en SIPAD-124).
2. HU14: alcance de la consulta para el perfil de estudiante y formato del PDF.
3. Confirmar que HU15, HU17, HU18 y HU20 quedan fuera del MVP y que HU19 queda parcial.

## 6. Próximos pasos

- **07/12:** backend de HU13 y HU14 y revisión visual móvil.
- **08/12:** pantallas de HU12, HU13 y HU14 y mejoras de UX.
- **09/12:** QA de las tres historias y pruebas integrales; regeneración de los documentos con las observaciones de la docente.
- **10/12:** revisión final de documentos y ensayo de la demostración.
- **11/12:** pruebas de la demo y entrega en Blackboard (SIPAD-89), dos días antes del límite del 13/12 a las 21:59.
