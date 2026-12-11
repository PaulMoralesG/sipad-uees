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
| Esquema de base de datos | [Gestión del esquema y migraciones](#gestión-del-esquema-y-migraciones) |
| Reglas de trabajo con Git | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| Documentación del Sprint 1 | [`docs/sprint1/`](docs/sprint1/) |
| Documentación del Sprint 2 | [`docs/sprint2/`](docs/sprint2/) |
| Documentación del Sprint 3 | [`docs/sprint3/`](docs/sprint3/README.md) |
| Documentación del Sprint 4 | [`docs/sprint4/`](docs/sprint4/README.md) |
| Sistema publicado (Render) | https://sipad-r58s.onrender.com |

## Equipo y módulos

| Integrante | Rol | Historias | Carpeta |
| --- | --- | --- | --- |
| Paúl Morales | Scrum Master | Aprobación e integración de PR; consolida la documentación | — |
| Edwin Baque | Product Owner | HU07, HU09 | `src/disponibilidad`, `src/demanda` |
| Alejandro Salgado | Arquitectura y BD; QA y pruebas | Estructura base y modelos; HU18; plan de pruebas y revisión de PR | `src/config`, `db/`, `src/notificaciones`, `tests/` |
| Wilson Muñoz | Backend – motor de horarios | HU10, HU11, HU16 | `src/horarios/motor` |
| Christian Cela | Backend – API e integración | HU01, HU02, HU17, HU19 | `src/seguridad`, `src/api`, `src/auditoria` |
| Cristian Mejía | Frontend | HU03, HU04, HU05, HU06, HU08 | `src/academico` |
| Steven Montenegro | Frontend y UX | HU12, HU13, HU14, HU15, HU20 | `src/horarios/vistas`, `src/reportes` |

## Calendario

| Sprint | Fechas | Meta |
| --- | --- | --- |
| Sprint 1 | 24/10 – 08/11/2026 | Documento Visión, Backlog y diseño gráfico del modelo |
| Sprint 2 | 09/11 – 22/11/2026 | Estructura base, login y gestión de datos base; diagrama de clases |
| Sprint 3 | 21/11 – 05/12/2026 | Catálogos, disponibilidad, demanda y primera versión del motor de horarios |
| Sprint 4 | 05/12 – 11/12/2026 | Ajuste manual, aprobación, publicación, consulta, pruebas integrales y exposición final |

## Tecnología

**Python 3.12 + Django 5.2 (LTS) + PostgreSQL**, arquitectura MVC (en Django: modelos, vistas y plantillas). En desarrollo local se puede usar SQLite sin instalar nada más.

## Cómo ejecutar el proyecto (local)

```bash
git clone https://github.com/PaulMoralesG/sipad-uees.git
cd sipad-uees/src
python -m venv .venv
# Windows: .venv\Scripts\activate    ·    Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate                 # crea las tablas y los 6 roles
python manage.py cargar_datos_demo       # datos de ejemplo (UEES, carreras, cursos, docentes, aulas)
python manage.py createsuperuser         # tu usuario administrador
python manage.py runserver               # abre http://127.0.0.1:8000
```

- `http://127.0.0.1:8000/` → inicio de sesión y panel de módulos.
- `http://127.0.0.1:8000/admin/` → mantenimiento de datos base (carreras, cursos, docentes, aulas, períodos, etc.).
- Pruebas: `python manage.py test`.

En desarrollo, el correo se muestra en la consola por defecto. En Render, SIPAD usa la [API transaccional de Brevo](https://developers.brevo.com/reference/send-transac-email) por HTTPS para recuperación de contraseña y confirmación de disponibilidad.

En las variables del servicio de Render, configura `BREVO_API_KEY` y `BREVO_SENDER_EMAIL` con un remitente verificado en Brevo. `BREVO_SENDER_NAME` es opcional. Para reutilizar la configuración existente, también se leen `SIPAD_BREVO_API_KEY` y, para el remitente, `BREVO_FROM_EMAIL` o `SIPAD_FROM_EMAIL`. Si `SIPAD_EMAIL_BACKEND` está definida, prevalece esa selección. Para usar Brevo, déjala sin valor o selecciona `config.email_backends.BrevoEmailBackend`.

En otros despliegues, SIPAD puede usar SMTP con `SIPAD_EMAIL_HOST`, `SIPAD_EMAIL_PORT` (587 por defecto), `SIPAD_EMAIL_HOST_USER`, `SIPAD_EMAIL_HOST_PASSWORD` y `SIPAD_FROM_EMAIL`. SMTP usa STARTTLS por defecto (`SIPAD_EMAIL_USE_TLS=1`).

Para usar PostgreSQL define las variables `SIPAD_DB_NAME`, `SIPAD_DB_USER`, `SIPAD_DB_PASSWORD`, `SIPAD_DB_HOST` y `SIPAD_DB_PORT`. Las migraciones de Django definen y crean el esquema de la aplicación.

Para cargar datos aislados de QA del motor de horarios, ejecutar `python manage.py cargar_datos_qa_sipad` desde `src` después de migrar. Véase [SIPAD-92 y sus escenarios](docs/sprint3/qa/datos_semilla_SIPAD-92.md).

## Despliegue en Render

SIPAD se publica en Render, desde la rama `develop`: https://sipad-r58s.onrender.com

| Dato | Valor |
| --- | --- |
| Configuración | [`render.yaml`](render.yaml) (servicio web `sipad` y base PostgreSQL `sipad-db`) |
| Despliegue | Automático con cada commit en `develop` |
| Construcción | [`src/build.sh`](src/build.sh): instala dependencias, ejecuta `collectstatic` y `migrate`, carga los datos de ejemplo (`cargar_datos_demo`, repetible), prepara los datos de la demostración del ajuste manual (`preparar_demo_ajuste`) y asegura el administrador inicial (`asegurar_admin_render`) |
| Plan | Gratuito. Para la entrega final se puede subir a `starter` (servicio) y `basic-256mb` (base), como indica `render.yaml` |
| Base de datos (verificado en el panel de Render el 30/11/2026) | PostgreSQL 18, región Oregón, 1 GB (6,9 % en uso). Creada el 28/11/2026 y **vence el 28/12/2026** según el panel. Al vencer queda inaccesible. Render da 14 días para ampliar el plan antes de eliminarla. El acceso externo está deshabilitado y el plan no incluye copias de seguridad |
| Servicio web (mismo día) | Se suspende tras 15 minutos sin visitas y tarda cerca de 1 minuto en volver (Render indica 50 segundos o más). El tiempo de despliegue se consulta en el panel de Render y es independiente del tiempo de reactivación por inactividad. Los puertos de correo 25, 465 y 587 están bloqueados |
| Credenciales | **No se publican aquí ni en el repositorio.** `SIPAD_SECRET_KEY` y las `SIPAD_DB_*` las genera o entrega Render; `DJANGO_SUPERUSER_*` y las claves de correo se configuran a mano en el panel de Render. Pídelas por interno al Scrum Master |

Fuente para los límites del servicio y de PostgreSQL: [plan gratuito de Render](https://render.com/docs/free).

Notas para el equipo:

- Las migraciones se aplican solas en cada despliegue. Quien cambie el modelo de datos debe incluir su migración en el PR, y la revisión de QA (Alejandro) la valida antes del merge.
- Antes de la demostración abre el sitio unos minutos antes, para que el servicio esté despierto.
- El build carga los datos de demostración. Para reproducir los escenarios del motor, ejecuta `cargar_datos_qa_sipad` en una base aislada.
- La suite se revalidó en PostgreSQL 18.7 aislado. En Render se comprobó la respuesta HTTPS de la pantalla pública de inicio de sesión y su hoja de estilos.
- Nunca subas contraseñas ni claves al repositorio. El archivo `.env` ya está ignorado por Git.
- Para conectar tu computadora a una base PostgreSQL propia, define las variables `SIPAD_DB_*` indicadas arriba; para programar sigue usando SQLite.

## Estructura del código

```
src/
├── config/            Configuración del proyecto (Alejandro)
├── seguridad/         Login, roles y usuarios – HU01, HU02 (Christian)
├── academico/         Datos base: estructura, cursos, períodos, docentes, aulas – HU03–HU06, HU08 (Cristian)
├── disponibilidad/    Disponibilidad docente – HU07 (Edwin)
├── demanda/           Demanda y paralelos – HU09 (Edwin)
├── horarios/          Horarios y asignaciones; motor/ = generación y choques – HU10, HU11, HU16 (Wilson); vistas – HU12, HU13 (Steven)
├── reportes/          Consultas, reportes e indicadores – HU14, HU15, HU20 (Steven)
├── notificaciones/    Correos automáticos – HU18 (Alejandro)
├── auditoria/         Bitácora – HU19 (Christian)
└── templates/         Plantillas HTML con el diseño UEES
```

Fuera de `src/`: `db/` (script de migraciones), `docs/` (entregables por Sprint), `tools/diagramas/` (generador de diagramas UML y E-R) y `render.yaml` (despliegue). La API del horario está en `horarios/api*.py` y las pruebas viven junto a cada módulo (`test_*.py`); no existen carpetas `src/api` ni `tests/` aparte. `reportes/` y `notificaciones/` están creadas como módulos base.

## Estado actual (Sprint 4, al 10/12/2026)

Resumen de lo integrado en `develop` durante el Sprint 4. El código se congeló el 10/12 con el merge del PR #134 (`18d4aa2`). El detalle de cada tarea está en el [tablero de Jira](https://sipad-uees.atlassian.net/jira/software/projects/SIPAD/boards/1) y los documentos del Sprint en [`docs/sprint4/`](docs/sprint4/README.md).

| Ya integrado en `develop` | En curso o pendiente de cierre |
| --- | --- |
| HU12: ajuste manual del horario. HU13: envío a aprobación, aprobación o rechazo (con observación) y publicación. HU14: consulta de «Mi horario», con el estudiante limitado a la carrera y el nivel de su ficha en pantalla, PDF y API (SIPAD-153, PR #134 y #137) | SIPAD-110: informe de las pruebas integrales, en revisión en el PR #116 |
| Descarga del horario publicado como PDF desde el servidor (SIPAD-131, PR #133) y resaltado único del menú lateral (SIPAD-155, PR #136) | SIPAD-111: documentos finales (Documento Visión, Informe y formatos), en revisión en el PR #131 |
| Flujo del horario: Borrador → En revisión → Aprobado o Rechazado → Publicado. Enviar y publicar corresponde a Coordinación y Administración; aprobar o rechazar, a la Dirección de carrera y Administración | SIPAD-152: guía rápida de usuario por perfil. SIPAD-112 y SIPAD-89: exposición final y entrega en Blackboard |
| La suite del proyecto cuenta con 350 pruebas en `18d4aa2`, sin fallos (QA, 10/12/2026) | Límites conocidos aprobados por el PO: importación desde Excel en el backlog (SIPAD-151) y Dirección con consulta de demanda y generación fuera de sus carreras (SIPAD-154) |

## Estado del Sprint 3 (al 30/11/2026)

El detalle de cada tarea está en el [tablero de Jira](https://sipad-uees.atlassian.net/jira/software/projects/SIPAD/boards/1); esta tabla resume lo que ya está en `develop`. Revisión de modelos, diagramas UML y E-R: [entrega SIPAD-46](docs/sprint2/revision_modelos_SIPAD-46.md).

| Ya integrado en `develop` | En revisión o pendiente |
| --- | --- |
| Modelos de las 26 tablas del diagrama entidad-relación y migraciones; 6 roles del sistema | HU01: bloqueo tras intentos fallidos (SIPAD-62) y recuperación de contraseña por correo en Render (SIPAD-63) |
| HU01 y HU02: inicio de sesión, usuarios, roles y permisos, y registro en bitácora | HU03: validación de códigos y eliminación (SIPAD-71) |
| HU03 y HU04: estructura institucional, planes de estudio y cursos, con sus pantallas | HU05: jornadas y franjas (SIPAD-79) y pantallas de período y jornadas |
| HU05: período académico; HU06: CRUD de docentes | HU06: campus y cursos habilitados, y pantallas de docentes |
| HU07 y HU09: disponibilidad docente y registro manual de demanda y paralelos, con sus pantallas | HU07: entrega real del correo de confirmación en Render. HU09: importación parcial desde Excel. HU08: aceptación del Product Owner |
| HU08: aulas y laboratorios, con menú de acciones en móvil | HU10 y HU11: QA de las reglas del motor (SIPAD-101). El generador ya lee reglas, pero el ajuste de búsqueda del PR #79 no quedó en el árbol integrado, calendario y bloqueo de envío (SIPAD-33) y pantalla de choques |
| HU10 y HU11: primera versión del generador de horarios y detección de choques de docente, aula y paralelo | HU16: configuración de reglas de asignación (API, pantalla y reglas) |

La suite del [commit integrado f772ebb](https://github.com/PaulMoralesG/sipad-uees/commit/f772ebb0e126d1ea0b19d03f10ec02d7148bf2ef) pasó 131 de 131 pruebas en SQLite, PostgreSQL 16.15 y PostgreSQL 18.7 aislados (30/11/2026). Un caso exploratorio de SIPAD-101 identificó una franja viable que el generador actual omite. Los datos aislados de QA del motor se cargan como se indica arriba.

## Gestión del Esquema y Migraciones

El esquema completo de la base de datos de SIPAD (tanto las tablas internas de Django como todas las tablas del dominio de negocio: institución, facultades, carreras, períodos, docentes, demanda, disponibilidad, horarios y reglas de asignación) se crea y versiona mediante las migraciones de Django.

### Requisitos previos
Antes de ejecutar las migraciones, asegúrese de tener definidas en su entorno las variables de conexión a PostgreSQL (de lo contrario, Django utilizará una base SQLite local):
- `SIPAD_DB_NAME`
- `SIPAD_DB_USER`
- `SIPAD_DB_PASSWORD`
- `SIPAD_DB_HOST`
- `SIPAD_DB_PORT`

### Ejecución
Desde la carpeta `db/`, ejecuta [`ejecutar.bat`](db/ejecutar.bat).
```bat
ejecutar.bat
```

El script muestra el servidor, el puerto, la base y el usuario de PostgreSQL antes de aplicar las migraciones. Si la migración falla, devuelve su código de salida.
