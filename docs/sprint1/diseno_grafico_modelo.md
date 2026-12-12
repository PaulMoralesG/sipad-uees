# SIPAD-14 - Diseño gráfico editable del modelo

**Responsable:** Alejandro Salgado Gaspar · **Fecha:** 27/10/2026 · **Sprint:** 1

Este anexo desarrolla el contexto, el dominio y el modelo entidad-relación de SIPAD. Las vistas SVG se visualizan directamente en GitHub. Cada vista incluye su fuente Mermaid editable y versionada, dentro de una sección desplegable. Las vistas parciales comparten las entidades que llevan el mismo nombre: representan un único modelo, dividido para conservar la legibilidad.

## Base y alcance

Se utilizaron [el Documento Visión](Sprint1_Documento_Vision_SIPAD.pdf), secciones 1 a 6, y [el esquema SQL de referencia](../examen_parcial_1/05_Base_de_Datos/schema.sql). Las figuras PNG existentes se conservan como referencia del documento original: [contexto](diagrama_contexto.png), [dominio](modelo_dominio.png) y [entidad-relación](diagrama_entidad_relacion.png).

El dominio expresa conceptos y multiplicidades del negocio; el modelo relacional detalla las tablas, atributos, PK y FK del SQL. El SQL es una referencia de diseño: el README establece que las tablas ejecutables se crean mediante migraciones Django. Este anexo no certifica equivalencia con las migraciones ni realiza la revisión de modelos del Sprint 2 (SIPAD-46). La validación independiente del documento corresponde a SIPAD-22.

## 1. Diagrama de contexto

SIPAD se representa como un solo proceso. Se incluyen los seis roles humanos y los dos sistemas externos de la sección 2.2. Los flujos describen información intercambiada, no permisos nuevos. Las consultas se limitan al alcance autorizado de cada rol.

![Vista gráfica 1 del modelo SIPAD](sipad14_01.svg)

<details>
<summary>Fuente editable de la vista 1</summary>

```mermaid
flowchart TB
    ADM["Administrador del sistema"]
    CO["Coordinador académico"]
    DIR["Director de carrera"]
    S(["SIPAD: planificación académica y asignación docente"])
    DOC["Docente"]
    EST["Estudiante"]
    TH["Talento Humano"]
    AC["Sistema académico institucional"]
    MAIL["Servicio de correo electrónico"]
    ADM -->|Usuarios, roles y parámetros| S
    S -->|Bitácora y resultados de sincronización| ADM
    CO -->|Datos base, demanda, reglas y ajustes| S
    S -->|Propuestas, choques y resultados de carga| CO
    DIR -->|Aprobación o rechazo con observaciones| S
    S -->|Propuesta de carrera e indicadores| DIR
    DOC -->|Disponibilidad y consulta propia| S
    S -->|Horario y carga asignada| DOC
    EST -->|Filtros de horario publicado| S
    S -->|Horario publicado y PDF| EST
    TH -->|Filtros de carga y costos| S
    S -->|Reporte de carga y costos, Excel| TH
    AC -->|Carreras, cursos y docentes| S
    S -->|Horarios publicados| AC
    S -->|Solicitud de envío de notificaciones| MAIL
```

</details>

El servicio de correo transporta los mensajes de RF19. La nómina, la matrícula y las calificaciones permanecen fuera de la frontera del sistema, de acuerdo con la sección 1.2 del Documento Visión.

## 2. Modelo de dominio

Las relaciones `||--o{` indican un padre y cero o más registros asociados. `o{--o{` expresa una relación muchos a muchos conceptual, materializada por una tabla asociativa en la sección 3. La multiplicidad estructural permite registrar un catálogo sin hijos durante su preparación; los mínimos de negocio al completar la planificación se documentan en la sección 4.

### 2.1 Estructura y oferta académica

![Vista gráfica 2 del modelo SIPAD](sipad14_02.svg)

<details>
<summary>Fuente editable de la vista 2</summary>

```mermaid
erDiagram
    Institucion ||--o{ Facultad : agrupa
    Institucion ||--o{ Campus : tiene
    Facultad ||--o{ Departamento : agrupa
    Facultad ||--o{ Carrera : ofrece
    Carrera ||--o{ PlanEstudio : organiza
    PlanEstudio o{--o{ Curso : contiene_por_nivel
```

</details>

### 2.2 Docentes, disponibilidad y valoración

![Vista gráfica 3 del modelo SIPAD](sipad14_03.svg)

<details>
<summary>Fuente editable de la vista 3</summary>

```mermaid
erDiagram
    Departamento ||--o{ Docente : agrupa
    Docente o{--o{ Campus : labora_en
    Docente o{--o{ Curso : habilitado_para
    Docente ||--o{ DisponibilidadDocente : registra
    PeriodoAcademico ||--o{ DisponibilidadDocente : delimita
    Docente ||--o{ ValorHoraDocente : tiene
    PeriodoAcademico ||--o{ ValorHoraDocente : determina
```

</details>

La valoración docente se identifica por docente y período. La disponibilidad representa franjas de día, hora inicial y hora final, no una asignación de clase.

### 2.3 Demanda y paralelos

![Vista gráfica 4 del modelo SIPAD](sipad14_04.svg)

<details>
<summary>Fuente editable de la vista 4</summary>

```mermaid
erDiagram
    PeriodoAcademico ||--o{ Demanda : planifica
    Carrera ||--o{ Demanda : solicita
    Curso ||--o{ Demanda : corresponde_a
    Campus ||--o{ Demanda : ubica
    Jornada ||--o{ Demanda : organiza
    Demanda ||--o{ Paralelo : origina
```

</details>

### 2.4 Horarios y recursos

![Vista gráfica 5 del modelo SIPAD](sipad14_05.svg)

<details>
<summary>Fuente editable de la vista 5</summary>

```mermaid
erDiagram
    PeriodoAcademico ||--o{ Horario : delimita
    Carrera ||--o{ Horario : versiona
    Horario ||--o{ AsignacionHorario : contiene
    Paralelo ||--o{ AsignacionHorario : recibe
    Docente ||--o{ AsignacionHorario : dicta
    Recurso ||--o{ AsignacionHorario : aloja
    Campus ||--o{ Recurso : contiene
    Recurso o{--o{ TipoUso : admite
```

</details>

### 2.5 Seguridad y trazabilidad

![Vista gráfica 6 del modelo SIPAD](sipad14_06.svg)

<details>
<summary>Fuente editable de la vista 6</summary>

```mermaid
erDiagram
    Docente |o--o{ Usuario : vinculo_opcional
    Usuario o{--o{ Rol : tiene
    Usuario |o--o{ Auditoria : identifica_actor
```

</details>

La relación opcional con docente representa el FK nullable del SQL. El esquema de referencia no impone unicidad de `usuario.id_docente`, por lo que el gráfico no presupone una relación uno a uno. La auditoría admite usuario nulo según el SQL; no representa autorización para omitir el actor en acciones autenticadas.

## 3. Modelo entidad-relación con PK y FK

Los nombres de tablas y atributos coinciden con `db/schema.sql`. PK = clave primaria; FK = clave foránea; UK = atributo único. Cuando varios atributos de una tabla llevan PK, forman una clave primaria compuesta. Las restricciones UNIQUE compuestas se explican después de las vistas.

`||--o{` indica que cada hijo referencia exactamente un padre; `|o--o{` permite padre nulo. Un FK no obliga a que el padre ya tenga hijos. Cada tabla se define con todos sus atributos en una vista; sus apariciones en otras vistas son referencias al mismo objeto.

### 3.1 Estructura institucional

![Vista gráfica 7 del modelo SIPAD](sipad14_07.svg)

<details>
<summary>Fuente editable de la vista 7</summary>

```mermaid
erDiagram
    institucion {
        serial id_institucion PK
        varchar nombre
        varchar ruc UK
        varchar direccion
    }
    facultad {
        serial id_facultad PK
        int id_institucion FK
        varchar codigo UK
        varchar nombre
    }
    departamento {
        serial id_departamento PK
        int id_facultad FK
        varchar nombre
    }
    carrera {
        serial id_carrera PK
        int id_facultad FK
        varchar codigo UK
        varchar nombre
        varchar modalidad
    }
    campus {
        serial id_campus PK
        int id_institucion FK
        varchar nombre
        varchar ciudad
    }
    institucion ||--o{ facultad : id_institucion
    facultad ||--o{ departamento : id_facultad
    facultad ||--o{ carrera : id_facultad
    institucion ||--o{ campus : id_institucion
```

</details>

### 3.2 Planes y cursos

![Vista gráfica 8 del modelo SIPAD](sipad14_08.svg)

<details>
<summary>Fuente editable de la vista 8</summary>

```mermaid
erDiagram
    plan_estudio {
        serial id_plan PK
        int id_carrera FK
        varchar codigo UK
        int anio_vigencia
        varchar estado
    }
    curso {
        serial id_curso PK
        varchar codigo UK
        varchar nombre
        int creditos
        int horas_teoria
        int horas_practica
        int horas_laboratorio
    }
    plan_estudio_curso {
        int id_plan PK,FK
        int id_curso PK,FK
        int nivel
    }
    carrera ||--o{ plan_estudio : id_carrera
    plan_estudio ||--o{ plan_estudio_curso : id_plan
    curso ||--o{ plan_estudio_curso : id_curso
```

</details>

### 3.3 Docentes y disponibilidad

![Vista gráfica 9 del modelo SIPAD](sipad14_09.svg)

<details>
<summary>Fuente editable de la vista 9</summary>

```mermaid
erDiagram
    periodo_academico {
        serial id_periodo PK
        varchar codigo UK
        date fecha_inicio
        date fecha_fin
        date fecha_limite_disponibilidad
        varchar estado
    }
    docente {
        serial id_docente PK
        int id_departamento FK
        varchar cedula UK
        varchar nombres
        varchar email UK
        varchar tipo_contrato
        int carga_maxima
    }
    docente_campus {
        int id_docente PK,FK
        int id_campus PK,FK
    }
    docente_curso {
        int id_docente PK,FK
        int id_curso PK,FK
        int prioridad
    }
    docente_valor_hora {
        int id_docente PK,FK
        int id_periodo PK,FK
        numeric valor_hora
        numeric evaluacion
    }
    disponibilidad_docente {
        serial id_disponibilidad PK
        int id_docente FK
        int id_periodo FK
        smallint dia_semana
        time hora_inicio
        time hora_fin
    }
    departamento ||--o{ docente : id_departamento
    docente ||--o{ docente_campus : id_docente
    campus ||--o{ docente_campus : id_campus
    docente ||--o{ docente_curso : id_docente
    curso ||--o{ docente_curso : id_curso
    docente ||--o{ docente_valor_hora : id_docente
    periodo_academico ||--o{ docente_valor_hora : id_periodo
    docente ||--o{ disponibilidad_docente : id_docente
    periodo_academico ||--o{ disponibilidad_docente : id_periodo
```

</details>

### 3.4 Recursos físicos

![Vista gráfica 10 del modelo SIPAD](sipad14_10.svg)

<details>
<summary>Fuente editable de la vista 10</summary>

```mermaid
erDiagram
    recurso {
        serial id_recurso PK
        int id_campus FK
        varchar codigo
        int capacidad
    }
    tipo_uso {
        serial id_tipo_uso PK
        varchar nombre UK
    }
    recurso_tipo_uso {
        int id_recurso PK,FK
        int id_tipo_uso PK,FK
    }
    campus ||--o{ recurso : id_campus
    recurso ||--o{ recurso_tipo_uso : id_recurso
    tipo_uso ||--o{ recurso_tipo_uso : id_tipo_uso
```

</details>

### 3.5 Demanda y paralelos

![Vista gráfica 11 del modelo SIPAD](sipad14_11.svg)

<details>
<summary>Fuente editable de la vista 11</summary>

```mermaid
erDiagram
    jornada {
        serial id_jornada PK
        varchar nombre
        time hora_inicio
        time hora_fin
    }
    demanda {
        serial id_demanda PK
        int id_periodo FK
        int id_curso FK
        int id_carrera FK
        int id_jornada FK
        int id_campus FK
        int num_paralelos
        int cupo
    }
    paralelo {
        serial id_paralelo PK
        int id_demanda FK
        varchar codigo
        int cupo
    }
    periodo_academico ||--o{ demanda : id_periodo
    curso ||--o{ demanda : id_curso
    carrera ||--o{ demanda : id_carrera
    jornada ||--o{ demanda : id_jornada
    campus ||--o{ demanda : id_campus
    demanda ||--o{ paralelo : id_demanda
```

</details>

### 3.6 Horarios y asignaciones

![Vista gráfica 12 del modelo SIPAD](sipad14_12.svg)

<details>
<summary>Fuente editable de la vista 12</summary>

```mermaid
erDiagram
    horario {
        serial id_horario PK
        int id_periodo FK
        int id_carrera FK
        int version
        varchar estado
        text observacion
    }
    asignacion_horario {
        serial id_asignacion PK
        int id_horario FK
        int id_paralelo FK
        int id_docente FK
        int id_recurso FK
        smallint dia_semana
        time hora_inicio
        time hora_fin
    }
    periodo_academico ||--o{ horario : id_periodo
    carrera ||--o{ horario : id_carrera
    horario ||--o{ asignacion_horario : id_horario
    paralelo ||--o{ asignacion_horario : id_paralelo
    docente ||--o{ asignacion_horario : id_docente
    recurso ||--o{ asignacion_horario : id_recurso
```

</details>

### 3.7 Usuarios, roles y auditoría

![Vista gráfica 13 del modelo SIPAD](sipad14_13.svg)

<details>
<summary>Fuente editable de la vista 13</summary>

```mermaid
erDiagram
    usuario {
        serial id_usuario PK
        int id_docente FK
        varchar username UK
        varchar hash_password
        varchar estado
    }
    rol {
        serial id_rol PK
        varchar nombre UK
    }
    usuario_rol {
        int id_usuario PK,FK
        int id_rol PK,FK
    }
    auditoria {
        serial id_auditoria PK
        int id_usuario FK
        timestamp fecha_hora
        varchar entidad
        varchar accion
        text detalle
    }
    docente |o--o{ usuario : id_docente
    usuario ||--o{ usuario_rol : id_usuario
    rol ||--o{ usuario_rol : id_rol
    usuario |o--o{ auditoria : id_usuario
```

</details>

### 3.8 Claves compuestas y restricciones que acompañan al gráfico

| Tabla | Restricción del esquema de referencia |
|---|---|
| plan_estudio_curso | PK (id_plan, id_curso); nivel > 0 |
| docente_campus | PK (id_docente, id_campus) |
| docente_curso | PK (id_docente, id_curso) |
| docente_valor_hora | PK (id_docente, id_periodo); valor_hora >= 0 |
| recurso_tipo_uso | PK (id_recurso, id_tipo_uso) |
| usuario_rol | PK (id_usuario, id_rol) |
| recurso | UNIQUE (id_campus, codigo); capacidad > 0 |
| horario | UNIQUE (id_periodo, id_carrera, version) |
| jornada, disponibilidad_docente, asignacion_horario | hora_inicio < hora_fin |
| periodo_academico | fecha_inicio < fecha_fin |
| disponibilidad_docente, asignacion_horario | dia_semana entre 1 y 7 |
| demanda, paralelo | cupo > 0; demanda.num_paralelos > 0 |

Las longitudes, precisión decimal, valores por defecto y demás CHECK del diseño permanecen en `db/schema.sql`; las vistas no los sustituyen. El SQL incluye los estados de horario Borrador, En revisión, Aprobado, Publicado y Rechazado. RF13 define que la aprobación conduce a publicación y el rechazo requiere observaciones; la secuencia operativa debe acordarse al implementar el flujo.

## 4. Reglas del negocio asociadas al diseño

| Regla | Representación y alcance |
|---|---|
| Datos institucionales y oferta | Cada facultad y campus pertenece a una institución; cada carrera y departamento a una facultad. Una carrera dispone de planes y estos asocian cursos por nivel. |
| Docentes habilitados | Los campus y cursos autorizados se materializan en docente_campus y docente_curso. La selección del docente debe respetar ambas relaciones. |
| Valoración por período | docente_valor_hora tiene una sola fila por docente y período mediante PK compuesta. El costo usa el valor del período planificado. |
| Disponibilidad | Cada franja pertenece a un docente y un período. RF07 exige respetar la fecha límite y la carga máxima. |
| Demanda completa | Al completar la planificación, cada demanda debe materializar los paralelos solicitados. El FK por sí solo permite cero paralelos mientras se prepara la carga. |
| Asignación coherente | El período y la carrera del horario deben ser compatibles con la demanda del paralelo; el recurso debe pertenecer al campus requerido. Estas coherencias entre caminos de FK necesitan validación de negocio. |
| Capacidad y tipo de recurso | El cupo del paralelo debe caber en el recurso y el tipo de uso debe ser adecuado para la actividad. El esquema actual no contiene una relación explícita curso/componente-tipo de uso; esa política queda por precisar al implementar RF10, sin inventar una FK en este entregable. |
| Choques | RF11 impide aprobar choques de docente, recurso o paralelo y excesos de carga. Dos intervalos del mismo día se solapan cuando inicio_A < fin_B e inicio_B < fin_A; los intervalos contiguos no se solapan. |
| Versiones de horario | El período, carrera y versión identifican una versión de horario. La política sobre qué versiones participan juntas en la detección de choques debe definirse para no tratar una alternativa histórica como una clase simultánea. |
| Seguridad y auditoría | Los roles limitan operaciones; el registro de auditoría conserva usuario, fecha/hora, entidad, acción y detalle. Las acciones autenticadas deben identificar al usuario. |

Las reglas de esta sección describen obligaciones del diseño. Su presencia en el documento no significa que estén implementadas por el SQL: este delega la detección de choques al motor de horarios y menciona EXCLUDE como opción futura.

## 5. Trazabilidad de los diagramas

| Requisitos del Documento Visión | Vista principal |
|---|---|
| RF01-RF02 y RF16 | Contexto; dominio 2.5; ER 3.7 |
| RF03 | Dominio 2.1; ER 3.1 |
| RF04 | Dominio 2.1; ER 3.2 |
| RF05 | Dominio 2.3 y 2.4; periodo_academico en ER 3.3, jornada en ER 3.5 |
| RF06-RF07 | Dominio 2.2; ER 3.3 |
| RF08 | Dominio 2.4; ER 3.4 |
| RF09 | Dominio 2.3; ER 3.5 |
| RF10-RF14 y RF20 | Contexto; dominio 2.3-2.4; ER 3.5-3.6 |
| RF15 | Contexto; docente_valor_hora, horario y asignacion_horario |
| RF17 | Contexto; reglas de negocio. Persistencia de parámetros por definir, sin tabla inventada. |
| RF18-RF19 | Sistemas externos en el contexto. El SQL de referencia no contiene tablas propias de sincronización o notificación. |

## 6. Entrega y revisión

Este archivo incorpora fuentes editables y vistas gráficas de las 26 tablas y todas las FK declaradas en el esquema SQL descargado de develop (commit de referencia del repositorio: 1b22c6ed83a22f90f19197e595e78e2fc3751ff1). Hace explícita la PK compuesta de docente_valor_hora, que en el PNG original aparecía solo con marcas FK, y detalla los vínculos de demanda con carrera y campus.

El Documento Visión y los PNG originales se conservan; este anexo es una ampliación gráfica versionada, no una sustitución silenciosa de las figuras del PDF. La revisión independiente de las figuras 2 y 3 del PDF sigue siendo SIPAD-22. La integración a develop queda sujeta al Pull Request y al flujo de revisión de CONTRIBUTING.md.

## 7. Regeneración de las vistas SVG

Las fuentes de los 13 diagramas están en los bloques Mermaid de este archivo. El script [generar_modelos.mjs](generar_modelos.mjs) interpreta la sintaxis utilizada aquí y genera las vistas SVG mediante Graphviz WebAssembly. Para regenerarlas desde un entorno local con Node.js:

```bash
npm install --no-save @viz-js/viz@3.25.0
node docs/sprint1/generar_modelos.mjs
```

El generador soporta exclusivamente los nodos, flujos y relaciones ER utilizados en este documento; si se incorpora otra sintaxis Mermaid debe ampliarse su interpretación. Las cardinalidades se imprimen como 1, 0..1 y 0..N en los SVG, equivalentes a las marcas de los bloques Mermaid. La generación se ejecutó para las 13 vistas sin errores. Se contrastó la cobertura de las vistas ER con las 26 tablas, 116 atributos y 35 FK del SQL de referencia.

## 8. Correspondencia con Django y base de datos compartida

La existencia de un servidor PostgreSQL compartido no modifica las entidades del dominio. Sí requiere distinguir el esquema lógico de referencia de la estructura física creada por las migraciones. Se revisaron `src/academico/models.py`, `src/academico/migrations/0001_initial.py`, `src/horarios/models.py`, `src/seguridad/models.py` y `src/config/settings.py` en develop. El PDF de contexto actualizado tiene 29 páginas y conserva el diseño de entidades; sus cambios se concentran en la organización del equipo.

### 8.1 Diferencias verificadas en el código

| Referencia lógica de este anexo y db/schema.sql | Implementación Django revisada |
|---|---|
| institucion.id_institucion | Institucion utiliza `id` automático; sin db_table explícito, la tabla esperada es academico_institucion. |
| docente_valor_hora con PK (id_docente, id_periodo) | DocenteValorHora tiene PK `id` BigAutoField; la combinación docente/período se protege con unique_together. Es una clave candidata única, no la PK física. |
| plan_estudio_curso con PK compuesta | PlanEstudioCurso tiene `id` y unique_together (plan, curso). |
| docente_curso con PK compuesta | DocenteCurso tiene `id` y unique_together (docente, curso). |
| docente_campus y recurso_tipo_uso | Se crean mediante ManyToManyField; sus nombres físicos y columnas los determina Django, no el SQL ilustrativo. |
| usuario, rol y usuario_rol | seguridad/models.py no declara estas tablas; no debe inferirse su existencia física a partir del diagrama lógico. Se debe contrastar la seguridad con las tablas de autenticación y grupos del proyecto y sus migraciones. |

Las cardinalidades del diseño no obligan a sustituir las PK automáticas de Django. Se debe mantener una única vía de creación de tablas mediante migraciones y evitar ejecutar el SQL ilustrativo encima de una base ya migrada. La cifra de 26 tablas de este anexo corresponde al esquema SQL de referencia, no a un inventario certificado del servidor: Django puede añadir tablas de autenticación, sesiones, administración, migraciones y relaciones automáticas.

### 8.2 Ajustes técnicos identificados para una implementación posterior

| Punto revisado | Ajuste recomendado |
|---|---|
| Jornada y PeriodoAcademico | Sus comparaciones de horas/fechas están en clean(); incorporar CheckConstraint mediante una migración nueva si se exige integridad también desde importadores, ORM y SQL directo. |
| AsignacionHorario | La validación de hora inicial menor que final está en clean(); reforzar con una restricción de BD. La compatibilidad de período/carrera/campus y los choques requieren validación del motor. |
| DocenteValorHora.valor_hora | El modelo permite DecimalField sin mínimo explícito; alinear con el CHECK valor_hora >= 0 del SQL de referencia mediante validador y restricción de BD. |
| Conexión PostgreSQL | settings.py obtiene credenciales desde variables de entorno y no fija OPTIONS de SSL. Confirmar los requisitos TLS del proveedor y configurar explícitamente la política admitida antes de usar el endpoint público desde otros entornos. |

`clean()` no se ejecuta automáticamente por llamar a `save()`; por ello, una validación de formulario no sustituye una restricción de base de datos. Las nuevas restricciones deben aplicarse después de revisar y sanear los datos que pudieran incumplirlas, sin editar migraciones iniciales ya utilizadas.

### 8.3 Límite de la comprobación remota

El intento de conexión de solo lectura no llegó a PostgreSQL: el entorno no pudo resolver el hostname público proporcionado. No se ejecutaron consultas de catálogo, pruebas de autenticación ni cambios sobre el servidor. La captura acredita que el acceso remoto está habilitado, pero no demuestra qué tablas o migraciones se han aplicado.

Antes de migrar la base compartida, falta verificar con acceso efectivo: inventario de tablas, django_migrations, restricciones existentes, datos incompatibles y respaldo recuperable. La comprobación se limita a estructura y agregados de integridad; no requiere extraer datos personales. Las credenciales suministradas no forman parte del anexo ni deben incluirse en el repositorio o en Jira.

Referencias técnicas: [validación de modelos Django 5.2](https://docs.djangoproject.com/en/5.2/ref/models/instances/#validating-objects) y [nombres físicos de tablas](https://docs.djangoproject.com/en/5.2/ref/models/options/#table-names).
