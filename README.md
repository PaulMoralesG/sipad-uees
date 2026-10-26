# SIPAD – Sistema de Planificación Académica y Asignación Docente

Proyecto de **Ingeniería de Software II** · Universidad de Especialidades Espíritu Santo (UEES)
**Equipo Scrum 3** · Docente: Ing. Victoria de Lourdes García Velásquez

SIPAD centraliza la información académica (carreras, planes de estudio, cursos, campus, jornadas y recursos), registra la disponibilidad de los docentes y genera horarios sin choques que la coordinación revisa, aprueba y publica.

## Gestión del proyecto

| Recurso | Enlace |
| --- | --- |
| Tablero Scrum (Jira) | https://sipad-uees.atlassian.net/jira/software/projects/SIPAD/boards/1 |
| Backlog | https://sipad-uees.atlassian.net/jira/software/projects/SIPAD/boards/1/backlog |
| Documento Visión (Sprint 1) | [`docs/sprint1/Sprint1_Documento_Vision_SIPAD.pdf`](docs/sprint1/Sprint1_Documento_Vision_SIPAD.pdf) |
| Diagrama entidad-relación | [`docs/sprint1/diagrama_entidad_relacion.png`](docs/sprint1/diagrama_entidad_relacion.png) |
| Esquema de base de datos | [`db/schema.sql`](db/schema.sql) |
| Reglas de trabajo con Git | [`CONTRIBUTING.md`](CONTRIBUTING.md) |

## Equipo y módulos

| Integrante | Rol | Historias | Carpeta |
| --- | --- | --- | --- |
| Paúl Morales | Scrum Master | Revisión e integración de PR | — |
| Edwin Baque | Product Owner | HU07, HU09 | `src/disponibilidad`, `src/demanda` |
| Alejandro Salgado | Arquitectura y BD | Estructura base y modelos | `src/config`, `db/` |
| Carlos Cabrera | Backend – motor de horarios | HU10, HU11, HU16 | `src/horarios/motor` |
| Christian Cela | Backend – API e integración | HU01, HU02, HU17 | `src/seguridad`, `src/api` |
| Cristian Mejía | Frontend | HU03, HU04, HU05, HU06, HU08 | `src/academico` |
| Steven Montenegro | Frontend y UX | HU12, HU13, HU14, HU15, HU20 | `src/horarios/vistas`, `src/reportes` |
| Wilson Muñoz | QA y documentación | HU18, HU19 + pruebas | `src/notificaciones`, `src/auditoria`, `tests/` |

## Calendario

| Sprint | Fechas | Meta |
| --- | --- | --- |
| Sprint 1 | 24/10 – 08/11/2026 | Documento Visión, Backlog y diseño gráfico del modelo |
| Sprint 2 | 09/11 – 22/11/2026 | Estructura base, login y gestión de datos base; diagrama de clases |
| Sprint 3 | 23/11 – 05/12/2026 | Motor de horarios, disponibilidad, demanda, aprobación |
| Sprint 4 | Semana del 05/12/2026 | Consultas, reportes, pruebas y exposición final |

## Tecnología

Propuesta: **Python + Django + PostgreSQL** (arquitectura MVC). Se confirma con el equipo antes del Sprint 2; la carpeta `src/` se llenará con la estructura base cuando se decida.

## Base de datos (local)

```bash
createdb sipad
psql -d sipad -f db/schema.sql
```
