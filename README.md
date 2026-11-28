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
| Sprint 3 | 23/11 – 05/12/2026 | Motor de horarios, disponibilidad, demanda, aprobación |
| Sprint 4 | Semana del 05/12/2026 | Consultas, reportes, pruebas y exposición final |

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

En desarrollo, el correo de recuperación se muestra en la consola. Para enviarlo en el despliegue con `SIPAD_DEBUG=0`, configura `SIPAD_EMAIL_HOST`, `SIPAD_EMAIL_PORT` (587 por defecto), `SIPAD_EMAIL_HOST_USER`, `SIPAD_EMAIL_HOST_PASSWORD` y `SIPAD_FROM_EMAIL` en el entorno. SMTP usa STARTTLS por defecto (`SIPAD_EMAIL_USE_TLS=1`).

Para usar PostgreSQL define las variables `SIPAD_DB_NAME`, `SIPAD_DB_USER`, `SIPAD_DB_PASSWORD`, `SIPAD_DB_HOST` y `SIPAD_DB_PORT`. El archivo [`db/schema.sql`](db/schema.sql) es la referencia en SQL del modelo; las tablas reales las crean las migraciones de Django.

Para cargar datos aislados de QA del motor de horarios, ejecutar `python manage.py cargar_datos_qa_sipad` desde `src` después de migrar. Véase [SIPAD-92 y sus escenarios](docs/sprint3/qa/datos_semilla_SIPAD-92.md).

## Base de datos compartida del equipo (PostgreSQL en la nube)

Creada por Wilson Muñoz el 27/10/2026 en databaseasp.net (servidor en la UE). Es la base común para las pruebas integradas y la demostración; para programar en tu computadora sigue usando SQLite.

| Dato | Valor |
| --- | --- |
| Servidor (acceso remoto) | `db76299.public.databaseasp.net` |
| Servidor (solo desde un sitio alojado en el mismo proveedor) | `db76299.databaseasp.net` |
| Puerto | `5432` |
| Usuario | `db76299` |
| Base de datos | `db76299` |
| Contraseña | **No se publica aquí.** Pídela por interno a Wilson o a Paúl. |

Para conectar Django a esta base, define las variables antes de ejecutar `manage.py`:

```bash
# Windows (PowerShell)
$env:SIPAD_DB_NAME="db76299"; $env:SIPAD_DB_USER="db76299"; $env:SIPAD_DB_HOST="db76299.public.databaseasp.net"; $env:SIPAD_DB_PORT="5432"; $env:SIPAD_DB_PASSWORD="<contraseña>"
# Linux / Mac
export SIPAD_DB_NAME=db76299 SIPAD_DB_USER=db76299 SIPAD_DB_HOST=db76299.public.databaseasp.net SIPAD_DB_PORT=5432 SIPAD_DB_PASSWORD='<contraseña>'
```

Reglas para no dañar la base compartida:

- **Nunca** subas la contraseña al repositorio (ni en código ni en commits). El archivo `.env` ya está ignorado por Git.
- Las migraciones (`python manage.py migrate`) sobre esta base las ejecuta **solo Alejandro** (responsable del modelo de datos), después de integrar los cambios en `develop`.
- Para ver los datos puedes usar pgAdmin o DBeaver con los datos de la tabla.

## Publicación (despliegue) en PythonAnywhere

Creado por Wilson Muñoz el 28/10/2026 para publicar la aplicación Django (API REST y pantallas) y presentarla al final del proyecto.

| Dato | Valor |
| --- | --- |
| Proveedor | PythonAnywhere – https://www.pythonanywhere.com/login/ |
| Vigencia | 1 mes; se renueva un mes adicional si hace falta para la entrega final |
| Usuario y contraseña | **No se publican aquí.** Los tiene Wilson (enviados por correo al Scrum Master). |

Pasos previstos para el despliegue (Sprint 4):

1. Clonar la rama `main` en la consola Bash de PythonAnywhere y crear el entorno virtual con `pip install -r src/requirements.txt`.
2. Configurar la aplicación web (WSGI) apuntando a `src/config/wsgi.py`.
3. Definir las variables `SIPAD_SECRET_KEY`, `SIPAD_DEBUG=False`, `SIPAD_ALLOWED_HOSTS` y las `SIPAD_DB_*` en el archivo WSGI o en el entorno, nunca en el repositorio.
4. Ejecutar `python manage.py migrate` y `collectstatic`.

> **Verificar antes del Sprint 4:** las cuentas gratuitas de PythonAnywhere restringen las conexiones salientes, por lo que podrían no conectarse a la base PostgreSQL externa (databaseasp.net). Probar la conexión al inicio; si falla, usar el plan pagado o la base que ofrece el mismo proveedor.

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

## Estado actual (estructura base, Sprint 2)

Revisión de modelos, diagramas UML y E-R editables, diferencias con el SQL de referencia y vistas para el examen: [entrega SIPAD-46](docs/sprint2/revision_modelos_SIPAD-46.md).

| Listo | Pendiente (responsable) |
| --- | --- |
| Modelos de las 26 tablas del diagrama entidad-relación + migraciones | Pantallas propias de cada módulo |
| 6 roles del sistema (grupos) | HU01: bloqueo tras 5 intentos y recuperación de contraseña (Christian) |
| Inicio de sesión y panel de módulos con diseño UEES | HU10/HU11: motor de generación y detección de choques (Wilson) |
| Mantenimiento de datos base en `/admin/` | HU07/HU09: registro de disponibilidad y carga de demanda desde Excel (Edwin) |
| Función base de solapamiento de franjas + 9 pruebas | Reportes (Steven); notificaciones (Alejandro) y bitácora automática (Christian) |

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
Desde la carpeta `db/`, ejecute:
```bat
ejecutar.bat
```

El script muestra el servidor, el puerto, la base y el usuario de PostgreSQL antes de aplicar las migraciones. Si la migración falla, devuelve su código de salida.
