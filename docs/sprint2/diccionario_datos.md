# Diccionario de datos – SIPAD

> Diccionario de datos elaborado a partir de `src/*/models.py` por Cristian Mejia. 
**. Los tipos son los equivalentes en PostgreSQL.

> **Fuente única:** por decisión del PO (17/11/2026, SIPAD-50) y con la aprobación del QA, las tablas se crean solo con los modelos y migraciones de Django; no hay scripts SQL paralelos. Este diccionario describe esos modelos.

## Convenciones

- Todas las tablas tienen una clave primaria `id` autogenerada (entero, PK), que no se repite en cada tabla de abajo.
- Los nombres de tabla siguen el formato de Django: `aplicación_modelo` en minúsculas.
- **Obligatorio = Sí** significa que el campo no puede quedar vacío ni nulo.
- Los campos de tipo FK se guardan como entero que apunta al `id` de otra tabla.


## Institucion (`academico_institucion`)

**Propósito:** Universidad o entidad dueña de la información. Raíz de la estructura institucional.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `nombre` | VARCHAR | 150 | Sí | – | – | Nombre de la institución. |
| `ruc` | VARCHAR | 13 | No | – | Único | RUC de la institución (13 dígitos). |
| `direccion` | VARCHAR | 200 | No | – | – | Dirección principal. |

## Facultad (`academico_facultad`)

**Propósito:** Facultad que pertenece a una institución.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `institucion` | INTEGER | – | Sí | FK → Institucion | No permite borrar el padre si hay hijos | Referencia a Institucion. |
| `codigo` | VARCHAR | 20 | Sí | – | Único | Código único de la facultad. |
| `nombre` | VARCHAR | 150 | Sí | – | – | Nombre de la facultad. |

## Departamento (`academico_departamento`)

**Propósito:** Departamento académico dentro de una facultad; agrupa a los docentes.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `facultad` | INTEGER | – | Sí | FK → Facultad | No permite borrar el padre si hay hijos | Referencia a Facultad. |
| `nombre` | VARCHAR | 150 | Sí | – | – | Nombre del departamento. |

## Carrera (`academico_carrera`)

**Propósito:** Carrera que ofrece una facultad, con su modalidad de estudio.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `facultad` | INTEGER | – | Sí | FK → Facultad | No permite borrar el padre si hay hijos | Referencia a Facultad. |
| `codigo` | VARCHAR | 20 | Sí | – | Único | Código único de la carrera. |
| `nombre` | VARCHAR | 150 | Sí | – | – | Nombre de la carrera. |
| `modalidad` | VARCHAR | 30 | Sí | – | Por defecto: Presencial; Valores: Presencial, Online, Híbrida | Modalidad de estudio. |

## Campus (`academico_campus`)

**Propósito:** Sede física de la institución donde hay aulas y se dictan clases.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `institucion` | INTEGER | – | Sí | FK → Institucion | No permite borrar el padre si hay hijos | Referencia a Institucion. |
| `nombre` | VARCHAR | 100 | Sí | – | – | Nombre del campus. |
| `ciudad` | VARCHAR | 80 | No | – | – | Ciudad donde se ubica. |

## Curso (`academico_curso`)

**Propósito:** Asignatura del catálogo, con sus créditos y su distribución de horas semanales.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `codigo` | VARCHAR | 20 | Sí | – | Único | Código único del curso. |
| `nombre` | VARCHAR | 150 | Sí | – | – | Nombre del curso. |
| `creditos` | SMALLINT | – | Sí | – | Mínimo 1 | Número de créditos. |
| `horas_teoria` | SMALLINT | – | Sí | – | ≥ 0; Por defecto: 0 | Horas semanales de teoría. |
| `horas_practica` | SMALLINT | – | Sí | – | ≥ 0; Por defecto: 0 | Horas semanales de práctica. |
| `horas_laboratorio` | SMALLINT | – | Sí | – | ≥ 0; Por defecto: 0 | Horas semanales de laboratorio. |

## PlanEstudio (`academico_planestudio`)

**Propósito:** Malla curricular vigente de una carrera.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `carrera` | INTEGER | – | Sí | FK → Carrera | No permite borrar el padre si hay hijos | Referencia a Carrera. |
| `codigo` | VARCHAR | 20 | Sí | – | Único | Código único del plan. |
| `anio_vigencia` | SMALLINT | – | Sí | – | ≥ 0 | Año desde el que rige el plan. |
| `estado` | VARCHAR | 20 | Sí | – | Por defecto: Vigente | Estado del plan. |

## PlanEstudioCurso (`academico_planestudiocurso`)

**Propósito:** Relación entre un plan de estudio y los cursos que lo componen, con el nivel en que se dicta cada uno.

**Unicidad combinada:** plan + curso.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `plan` | INTEGER | – | Sí | FK → PlanEstudio | Se borra junto con el padre | Referencia a PlanEstudio. |
| `curso` | INTEGER | – | Sí | FK → Curso | No permite borrar el padre si hay hijos | Referencia a Curso. |
| `nivel` | SMALLINT | – | Sí | – | Mínimo 1 | Nivel o semestre de la malla en que se dicta el curso. |

## Jornada (`academico_jornada`)

**Propósito:** Franja horaria de clases (por ejemplo matutina o nocturna).

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `nombre` | VARCHAR | 40 | Sí | – | – | Nombre de la jornada. |
| `hora_inicio` | TIME | – | Sí | – | – | Hora en que empieza la jornada. |
| `hora_fin` | TIME | – | Sí | – | – | Hora en que termina; debe ser posterior al inicio. |

## PeriodoAcademico (`academico_periodoacademico`)

**Propósito:** Período lectivo en el que se planifican horarios, con sus fechas y estado.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `codigo` | VARCHAR | 20 | Sí | – | Único | Código único del período. |
| `fecha_inicio` | DATE | – | Sí | – | – | Fecha de inicio. |
| `fecha_fin` | DATE | – | Sí | – | – | Fecha de fin; posterior al inicio. |
| `fecha_limite_disponibilidad` | DATE | – | No | – | – | Fecha límite para que los docentes registren su disponibilidad. |
| `estado` | VARCHAR | 20 | Sí | – | Por defecto: Planificación; Valores: Planificación, En curso, Cerrado | Estado del período. |

## Docente (`academico_docente`)

**Propósito:** Profesor que puede recibir asignaciones, con su contrato y carga máxima semanal.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `departamento` | INTEGER | – | Sí | FK → Departamento | No permite borrar el padre si hay hijos | Referencia a Departamento. |
| `cedula` | VARCHAR | 10 | Sí | – | Único | Cédula única del docente. |
| `nombres` | VARCHAR | 150 | Sí | – | – | Nombres del docente. |
| `email` | VARCHAR | 254 | Sí | – | Único | Correo electrónico único. |
| `tipo_contrato` | VARCHAR | 30 | Sí | – | – | Tipo de contrato del docente. |
| `carga_maxima` | SMALLINT | – | Sí | – | Mínimo 1 | Máximo de horas semanales que puede asumir. |

## DocenteCurso (`academico_docentecurso`)

**Propósito:** Cursos que un docente está habilitado para dictar, con su prioridad.

**Unicidad combinada:** docente + curso.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `docente` | INTEGER | – | Sí | FK → Docente | Se borra junto con el padre | Referencia a Docente. |
| `curso` | INTEGER | – | Sí | FK → Curso | Se borra junto con el padre | Referencia a Curso. |
| `prioridad` | SMALLINT | – | Sí | – | ≥ 0; Por defecto: 1 | Preferencia del docente para ese curso (1 es la más alta). |

## DocenteValorHora (`academico_docentevalorhora`)

**Propósito:** Valor hora y evaluación de un docente en un período.

**Unicidad combinada:** docente + periodo.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `docente` | INTEGER | – | Sí | FK → Docente | Se borra junto con el padre | Referencia a Docente. |
| `periodo` | INTEGER | – | Sí | FK → PeriodoAcademico | Se borra junto con el padre | Referencia a PeriodoAcademico. |
| `valor_hora` | NUMERIC | 8,2 | Sí | – | – | Valor por hora de clase. |
| `evaluacion` | NUMERIC | 5,2 | No | – | – | Calificación de la evaluación docente en el período. |

## TipoUso (`academico_tipouso`)

**Propósito:** Tipo de uso de un recurso físico (por ejemplo aula de teoría o laboratorio).

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `nombre` | VARCHAR | 60 | Sí | – | Único | Nombre único del tipo de uso. |

## Recurso (`academico_recurso`)

**Propósito:** Recurso físico (aula o laboratorio) de un campus, con su capacidad y los tipos de uso que admite.

**Unicidad combinada:** campus + codigo.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `campus` | INTEGER | – | Sí | FK → Campus | No permite borrar el padre si hay hijos | Referencia a Campus. |
| `codigo` | VARCHAR | 20 | Sí | – | – | Código del recurso; único dentro de su campus. |
| `capacidad` | SMALLINT | – | Sí | – | Mínimo 1 | Cantidad máxima de personas. |

## Demanda (`demanda_demanda`)

**Propósito:** Demanda de un curso en un período: cuántos paralelos y con qué cupo se necesitan por carrera, jornada y campus.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `periodo` | INTEGER | – | Sí | FK → PeriodoAcademico | Se borra junto con el padre | Referencia a PeriodoAcademico. |
| `curso` | INTEGER | – | Sí | FK → Curso | No permite borrar el padre si hay hijos | Referencia a Curso. |
| `carrera` | INTEGER | – | Sí | FK → Carrera | No permite borrar el padre si hay hijos | Referencia a Carrera. |
| `jornada` | INTEGER | – | Sí | FK → Jornada | No permite borrar el padre si hay hijos | Referencia a Jornada. |
| `campus` | INTEGER | – | Sí | FK → Campus | No permite borrar el padre si hay hijos | Referencia a Campus. |
| `num_paralelos` | SMALLINT | – | Sí | – | Mínimo 1 | Cantidad de paralelos a abrir. |
| `cupo` | SMALLINT | – | Sí | – | Mínimo 1 | Cupo por paralelo. |

## Paralelo (`demanda_paralelo`)

**Propósito:** Grupo concreto de un curso generado a partir de una demanda.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `demanda` | INTEGER | – | Sí | FK → Demanda | Se borra junto con el padre | Referencia a Demanda. |
| `codigo` | VARCHAR | 10 | Sí | – | – | Código del paralelo (por ejemplo A, B). |
| `cupo` | SMALLINT | – | Sí | – | Mínimo 1 | Cupo del paralelo. |

## DisponibilidadDocente (`disponibilidad_disponibilidaddocente`)

**Propósito:** Franjas de día y hora en las que un docente puede dictar clases en un período.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `docente` | INTEGER | – | Sí | FK → Docente | Se borra junto con el padre | Referencia a Docente. |
| `periodo` | INTEGER | – | Sí | FK → PeriodoAcademico | Se borra junto con el padre | Referencia a PeriodoAcademico. |
| `dia_semana` | SMALLINT | – | Sí | – | ≥ 0; Valores: 1 a 7 | Día de la semana (1 lunes a 7 domingo). |
| `hora_inicio` | TIME | – | Sí | – | – | Hora de inicio de la franja. |
| `hora_fin` | TIME | – | Sí | – | – | Hora de fin; posterior al inicio. |

## Horario (`horarios_horario`)

**Propósito:** Propuesta de horario de una carrera en un período, con su versión y su estado de aprobación.

**Unicidad combinada:** periodo + carrera + version.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `periodo` | INTEGER | – | Sí | FK → PeriodoAcademico | Se borra junto con el padre | Referencia a PeriodoAcademico. |
| `carrera` | INTEGER | – | Sí | FK → Carrera | No permite borrar el padre si hay hijos | Referencia a Carrera. |
| `version` | SMALLINT | – | Sí | – | ≥ 0; Por defecto: 1 | Número de versión de la propuesta. |
| `estado` | VARCHAR | 20 | Sí | – | Por defecto: Borrador; Valores: Borrador, En revisión, Aprobado, Publicado, Rechazado | Estado de aprobación del horario. |
| `observacion` | TEXT | – | No | – | – | Observaciones del revisor, por ejemplo al rechazar. |

## AsignacionHorario (`horarios_asignacionhorario`)

**Propósito:** Bloque de clase asignado: qué paralelo, con qué docente, en qué recurso, día y hora.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `horario` | INTEGER | – | Sí | FK → Horario | Se borra junto con el padre | Referencia a Horario. |
| `paralelo` | INTEGER | – | Sí | FK → Paralelo | Se borra junto con el padre | Referencia a Paralelo. |
| `docente` | INTEGER | – | Sí | FK → Docente | No permite borrar el padre si hay hijos | Referencia a Docente. |
| `recurso` | INTEGER | – | Sí | FK → Recurso | No permite borrar el padre si hay hijos | Referencia a Recurso. |
| `dia_semana` | SMALLINT | – | Sí | – | ≥ 0; Valores: 1 a 7 | Día de la semana (1 lunes a 7 domingo). |
| `hora_inicio` | TIME | – | Sí | – | – | Hora de inicio del bloque. |
| `hora_fin` | TIME | – | Sí | – | – | Hora de fin; posterior al inicio. |

## ReglaAsignacion (`horarios_reglaasignacion`)

**Propósito:** Regla configurable del generador (parámetros como el máximo de horas continuas, la pausa mínima o la duración de la hora académica) que se ajusta sin tocar el código. Puede ser global o por período y carrera; la más específica tiene prioridad.

**Unicidad combinada:** código + período + carrera. Como el período y la carrera pueden quedar vacíos, cada combinación (con ambos, solo período, solo carrera, ninguno) se controla con su propia restricción.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `codigo` | VARCHAR | 60 | Sí | – | – | Código estable con el que el motor encuentra la regla (por ejemplo MAX_HORAS_CONTINUAS). |
| `nombre` | VARCHAR | 150 | Sí | – | – | Nombre visible de la regla. |
| `tipo` | VARCHAR | 20 | Sí | – | Valores: PRIORIDAD, RESTRICCION | Si es una prioridad o una restricción del generador. |
| `periodo` | INTEGER | – | No | FK → PeriodoAcademico | Se borra junto con el padre | Período al que aplica; vacío si es general. |
| `carrera` | INTEGER | – | No | FK → Carrera | Se borra junto con el padre | Carrera a la que aplica; vacío si aplica a todas. |
| `tipo_valor` | VARCHAR | 10 | Sí | – | Valores: ENTERO, BOOLEANO, TEXTO, LISTA | Cómo se interpreta el campo valor (entero, booleano, texto o lista). |
| `valor` | TEXT | – | Sí | – | – | Valor de la regla guardado como texto. |
| `unidad` | VARCHAR | 30 | No | – | – | Unidad del valor (horas académicas, minutos); vacío si no aplica. |
| `descripcion` | TEXT | – | No | – | – | Explicación de la regla y de dónde sale su valor. |
| `activa` | BOOLEAN | – | Sí | – | Por defecto: True | Si la regla se aplica o está desactivada. |

## Auditoria (`auditoria_auditoria`)

**Propósito:** Bitácora de acciones de los usuarios sobre las entidades del sistema.

| Campo | Tipo | Tamaño | Obligatorio | Clave | Restricciones | Descripción |
|---|---|---|---|---|---|---|
| `id` | INTEGER | – | Sí | PK | Autogenerado | Identificador del registro. |
| `usuario` | INTEGER | – | No | FK → Usuario (auth_user) | Queda vacío si se borra el padre | Usuario que realizó la acción; queda vacío si el usuario se elimina. |
| `fecha_hora` | TIMESTAMP | – | Sí | – | – | Fecha y hora del registro, asignada automáticamente. |
| `entidad` | VARCHAR | 60 | Sí | – | – | Nombre de la entidad afectada. |
| `accion` | VARCHAR | 20 | Sí | – | Valores: CREAR, MODIFICAR, ELIMINAR | Acción realizada. |
| `detalle` | TEXT | – | No | – | – | Detalle de lo que cambió. |

## Relaciones muchos a muchos

| Modelo | Campo | Con | Tabla intermedia |
|---|---|---|---|
| PlanEstudio | `cursos` | Curso | PlanEstudioCurso |
| Docente | `campus` | Campus | Automática de Django (academico_docente_campus) |
| Docente | `cursos` | Curso | DocenteCurso |
| Recurso | `tipos_uso` | TipoUso | Automática de Django (academico_recurso_tipos_uso) |

## Pendientes por documentar

- **Usuarios y roles:** `src/seguridad/models.py` está vacío; la autenticación usa las tablas estándar de Django. No se documentan por ahora.
- **Tabla de reglas** (`horarios_reglaasignacion`): ya está descrita arriba; es la propuesta del PR #12 (SIPAD-50 y SIPAD-51) en Django, con hora académica de 60 minutos y prioridad del período sobre la regla global. Se ajusta si el PR cambia.
- **Relación curso – tipo de aula** (SIPAD-52): depende de la decisión de Edwin. Queda pendiente hasta cuando decida Edwin; debe quedar como modelo y migración de Django.
- **Cambios de SIPAD-54** (versión del horario para detectar choques): confirmar si agrega campos. Queda pendiente de confirmar si agrega campos
- Tablas internas de Django (sesiones, permisos, administración, migraciones): se mencionan, no se detallan.
