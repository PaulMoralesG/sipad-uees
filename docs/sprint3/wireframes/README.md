# Wireframes – Sprint 3

Prototipos de pantallas de SIPAD (Balsamiq) de las historias de usuario del Sprint 3. Usan la misma guía de estilo y plantilla base del Sprint 2: ver `guia_estilo.png`, `plantilla_web.png` y `plantilla_movil.png` en [`docs/sprint2/wireframes/`](../../sprint2/wireframes/).

## Formato de los archivos

Cada HU se entrega en sus dos versiones, web y móvil, igual que en el Documento Visión y en el Acta de Constitución:

- `HU0X_web.png` (pantalla web)
- `HU0X_movil.png` (pantalla móvil)
- `SIPAD_Wireframes_Sprint3.bmpr` (archivo editable de Balsamiq con todo el Sprint)

Si una HU tiene más de una pantalla, se agrega un sufijo corto, por ejemplo `HU10_web_resultado.png`.

Los borradores de todas las HU están en el proyecto de Balsamiq "SIPAD – Wireframes Sprint 3 y 4", con la guía de estilo y las plantillas web y móvil. Cada responsable los revisa, los ajusta si hace falta, exporta el PNG y lo sube.

## Wireframes por historia de usuario

Los wireframes los hace el equipo de frontend. Backend se ajusta al diseño y el Product Owner valida cada pantalla contra los criterios de aceptación.

| HU | Pantalla | Versiones | Tarea Jira | Responsable | Entrega |
|---|---|---|---|---|---|
| HU07 | Registrar mi disponibilidad | web y móvil | SIPAD-113 | David | 25/11 |
| HU09 | Cargar demanda académica | web y móvil | SIPAD-113 | David | 25/11 |
| HU08 | Registrar aulas y laboratorios | web y móvil | SIPAD-114 | David | 25/11 |
| HU10 | Generar propuesta de horario | web y móvil | SIPAD-113 | David | 25/11 |
| HU11 | Detectar choques de horario | web y móvil | SIPAD-115 | Steven | 26/11 |
| HU16 | Configurar reglas de asignación | web y móvil | SIPAD-115 | Steven | 26/11 |
| HU13 | Aprobar y publicar horario | web y móvil | SIPAD-116 | Steven | 02/12 |
| HU14 | Consultar mi horario | web y móvil | SIPAD-116 | Steven | 02/12 |
| HU12 | Ajustar horario manualmente (Sprint 4) | web y móvil | SIPAD-118 | Steven | 05/12 |
| HU15 | Generar reporte de carga y costo | web y móvil | SIPAD-142 | David | 27/11 |
| HU17 | Sincronizar con el sistema académico | web y móvil | SIPAD-142 | David | 27/11 |
| HU18 | Recibir notificaciones | web y móvil | SIPAD-142 | David | 27/11 |
| HU19 | Consultar bitácora de auditoría | web y móvil | SIPAD-142 | David | 27/11 |
| HU20 | Ver panel de indicadores | web y móvil | SIPAD-142 | David | 27/11 |

## Cómo se sube

Cada integrante exporta sus pantallas desde Balsamiq (PNG), las copia en esta carpeta y las sube en su rama `feature/SIPAD-XX-...` creada desde `develop`, con Pull Request a `develop` y revisión de Alejandro. El Product Owner (Edwin) valida las pantallas.
