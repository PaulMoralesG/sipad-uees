# Minuta del ensayo final y la retrospectiva del Sprint 4

**Proyecto:** SIPAD · Equipo Scrum 3 · Ingeniería de Software II (UEES)
**Fecha:** viernes 11/12/2026, 19:00
**Elabora:** Paúl Andrés Morales García (Scrum Master) · Tareas Jira: SIPAD-112 y SIPAD-111
**Alcance:** ensayo de la presentación final del 12/12 con cronómetro y cierre del Sprint 4 (retrospectiva). Continúa la [minuta de arranque del Sprint 4](Minuta_Arranque_Sprint4_2026-12-05.md).

## 1. Participantes

- **Asistieron:** Edwin Baque (Product Owner), Alejandro Salgado (QA), Cristian David Mejía y Paúl Morales (Scrum Master).
- **No pudieron asistir:** Wilson Muñoz, Steven Montenegro y Christian Cela. Lo tratado se les compartió en el grupo del equipo.

## 2. Ensayo de la presentación

- Se ensayó el recorrido de la presentación final, con la guía de Alejandro como guion y con cronómetro.
- El recorrido duró unos 17 minutos. La guía lo plantea en 14,5 minutos, dentro de los 15 de exposición, más 5 de preguntas. El tiempo se puede mejorar con la práctica.
- Reparto según la guía: Paúl apertura y cierre, Edwin la visión del producto, Wilson Administrador y Estudiante, David Coordinador y la publicación, Steven Director y Christian Cela Docente.

## 3. Retrospectiva del Sprint 4

**Qué salió bien**

- Se vio el ciclo completo funcionando en producción (Render): demanda académica, propuestas sin choques, ajuste manual, aprobación, publicación y consulta del horario.
- Cada paso quedó registrado en la bitácora, con el usuario y la fecha.
- El MVP se entrega con la suite automatizada sin fallos (350 pruebas: 347 aprobadas y 3 omitidas por diseño, en la corrida sobre develop `18d4aa2`) y con las pruebas integrales del flujo completo en Render.
- Lo que quedó fuera del MVP está registrado en el backlog del producto: HU15, HU17 a HU20 (SIPAD-38 a SIPAD-42) y la importación desde Excel (SIPAD-151).

**Qué se puede mejorar**

- Los tiempos de la presentación: bajar de los 17 minutos del ensayo hacia los 14,5 previstos.

**Hechos del Sprint que el Scrum Master llevó, registrados en Jira y GitHub**

- El Sprint de siete días obligó a congelar el código el 10/12 a las 12:00, antes de las pruebas finales.
- Las decisiones del Product Owner por mensaje se registraron el mismo día en Jira y permitieron cerrar el alcance sin detener el trabajo.
- El cambio decidido a dos días del cierre (SIPAD-153) necesitó dos rondas de QA.
- La revisión de QA de cada Pull Request evitó que llegaran defectos críticos a producción.

## 4. Para la presentación del 12/12

Según la guía de la presentación final (Alejandro Salgado, versión del 11/12):

- Abrir Render unos 10 minutos antes, porque el plan gratuito tarda en despertar.
- No integrar cambios en `develop` entre el ensayo y la presentación, porque cada integración vuelve a desplegar Render.
- Al terminar la presentación, Wilson Muñoz desactiva las cinco cuentas `demo.*` y Alejandro verifica y lo registra en Jira.

## 5. Estado de las tareas

| Tarea | Responsable | Estado |
|---|---|---|
| SIPAD-112 (exposición final y demostración) | Paúl Morales | Se cierra con esta minuta |
| SIPAD-111 (integración documental final) | Paúl Morales | Se cierra con esta minuta |
| SIPAD-89 (entrega en Blackboard) y SIPAD-152 (guía de usuario) | Paúl Morales | Se cierran con la subida a Blackboard, hasta el 13/12 a las 21:59 |
