-- =====================================================================
-- SIPAD – Sistema de Planificación Académica y Asignación Docente
-- Esquema de base de datos (PostgreSQL) – derivado del diagrama
-- entidad-relación del Documento Visión (Sprint 1, Figura 3).
-- Responsable del módulo: Alejandro Salgado (Arquitectura y BD)
-- =====================================================================

-- ---------- Estructura institucional ----------
CREATE TABLE institucion (
    id_institucion  SERIAL PRIMARY KEY,
    nombre          VARCHAR(150) NOT NULL,
    ruc             VARCHAR(13)  UNIQUE,
    direccion       VARCHAR(200)
);

CREATE TABLE facultad (
    id_facultad     SERIAL PRIMARY KEY,
    id_institucion  INT NOT NULL REFERENCES institucion(id_institucion),
    codigo          VARCHAR(20)  NOT NULL UNIQUE,
    nombre          VARCHAR(150) NOT NULL
);

CREATE TABLE departamento (
    id_departamento SERIAL PRIMARY KEY,
    id_facultad     INT NOT NULL REFERENCES facultad(id_facultad),
    nombre          VARCHAR(150) NOT NULL
);

CREATE TABLE carrera (
    id_carrera      SERIAL PRIMARY KEY,
    id_facultad     INT NOT NULL REFERENCES facultad(id_facultad),
    codigo          VARCHAR(20)  NOT NULL UNIQUE,
    nombre          VARCHAR(150) NOT NULL,
    modalidad       VARCHAR(30)  NOT NULL DEFAULT 'Presencial'
);

CREATE TABLE campus (
    id_campus       SERIAL PRIMARY KEY,
    id_institucion  INT NOT NULL REFERENCES institucion(id_institucion),
    nombre          VARCHAR(100) NOT NULL,
    ciudad          VARCHAR(80)
);

-- ---------- Oferta académica ----------
CREATE TABLE plan_estudio (
    id_plan         SERIAL PRIMARY KEY,
    id_carrera      INT NOT NULL REFERENCES carrera(id_carrera),
    codigo          VARCHAR(20) NOT NULL UNIQUE,
    anio_vigencia   INT NOT NULL,
    estado          VARCHAR(20) NOT NULL DEFAULT 'Vigente'
);

CREATE TABLE curso (
    id_curso          SERIAL PRIMARY KEY,
    codigo            VARCHAR(20)  NOT NULL UNIQUE,
    nombre            VARCHAR(150) NOT NULL,
    creditos          INT NOT NULL CHECK (creditos > 0),
    horas_teoria      INT NOT NULL DEFAULT 0 CHECK (horas_teoria >= 0),
    horas_practica    INT NOT NULL DEFAULT 0 CHECK (horas_practica >= 0),
    horas_laboratorio INT NOT NULL DEFAULT 0 CHECK (horas_laboratorio >= 0)
);

CREATE TABLE plan_estudio_curso (
    id_plan   INT NOT NULL REFERENCES plan_estudio(id_plan),
    id_curso  INT NOT NULL REFERENCES curso(id_curso),
    nivel     INT NOT NULL CHECK (nivel > 0),
    PRIMARY KEY (id_plan, id_curso)
);

CREATE TABLE jornada (
    id_jornada  SERIAL PRIMARY KEY,
    nombre      VARCHAR(40) NOT NULL,          -- Matutina, Vespertina, Nocturna, Fin de semana
    hora_inicio TIME NOT NULL,
    hora_fin    TIME NOT NULL,
    CHECK (hora_inicio < hora_fin)
);

CREATE TABLE periodo_academico (
    id_periodo                 SERIAL PRIMARY KEY,
    codigo                     VARCHAR(20) NOT NULL UNIQUE,
    fecha_inicio               DATE NOT NULL,
    fecha_fin                  DATE NOT NULL,
    fecha_limite_disponibilidad DATE,
    estado                     VARCHAR(20) NOT NULL DEFAULT 'Planificación',
    CHECK (fecha_inicio < fecha_fin)
);

-- ---------- Docentes ----------
CREATE TABLE docente (
    id_docente      SERIAL PRIMARY KEY,
    id_departamento INT NOT NULL REFERENCES departamento(id_departamento),
    cedula          VARCHAR(10)  NOT NULL UNIQUE,
    nombres         VARCHAR(150) NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    tipo_contrato   VARCHAR(30)  NOT NULL,
    carga_maxima    INT NOT NULL CHECK (carga_maxima > 0)   -- horas semanales
);

CREATE TABLE docente_campus (
    id_docente INT NOT NULL REFERENCES docente(id_docente),
    id_campus  INT NOT NULL REFERENCES campus(id_campus),
    PRIMARY KEY (id_docente, id_campus)
);

CREATE TABLE docente_curso (
    id_docente INT NOT NULL REFERENCES docente(id_docente),
    id_curso   INT NOT NULL REFERENCES curso(id_curso),
    prioridad  INT NOT NULL DEFAULT 1,
    PRIMARY KEY (id_docente, id_curso)
);

CREATE TABLE docente_valor_hora (
    id_docente  INT NOT NULL REFERENCES docente(id_docente),
    id_periodo  INT NOT NULL REFERENCES periodo_academico(id_periodo),
    valor_hora  NUMERIC(8,2) NOT NULL CHECK (valor_hora >= 0),
    evaluacion  NUMERIC(5,2),
    PRIMARY KEY (id_docente, id_periodo)
);

CREATE TABLE disponibilidad_docente (
    id_disponibilidad SERIAL PRIMARY KEY,
    id_docente        INT NOT NULL REFERENCES docente(id_docente),
    id_periodo        INT NOT NULL REFERENCES periodo_academico(id_periodo),
    dia_semana        SMALLINT NOT NULL CHECK (dia_semana BETWEEN 1 AND 7),
    hora_inicio       TIME NOT NULL,
    hora_fin          TIME NOT NULL,
    CHECK (hora_inicio < hora_fin)
);

-- ---------- Recursos físicos ----------
CREATE TABLE recurso (
    id_recurso SERIAL PRIMARY KEY,
    id_campus  INT NOT NULL REFERENCES campus(id_campus),
    codigo     VARCHAR(20) NOT NULL,
    capacidad  INT NOT NULL CHECK (capacidad > 0),
    UNIQUE (id_campus, codigo)
);

CREATE TABLE tipo_uso (
    id_tipo_uso SERIAL PRIMARY KEY,
    nombre      VARCHAR(60) NOT NULL UNIQUE   -- Teoría, Laboratorio de cómputo, Auditorio...
);

CREATE TABLE recurso_tipo_uso (
    id_recurso  INT NOT NULL REFERENCES recurso(id_recurso),
    id_tipo_uso INT NOT NULL REFERENCES tipo_uso(id_tipo_uso),
    PRIMARY KEY (id_recurso, id_tipo_uso)
);

-- ---------- Demanda y paralelos ----------
CREATE TABLE demanda (
    id_demanda    SERIAL PRIMARY KEY,
    id_periodo    INT NOT NULL REFERENCES periodo_academico(id_periodo),
    id_curso      INT NOT NULL REFERENCES curso(id_curso),
    id_carrera    INT NOT NULL REFERENCES carrera(id_carrera),
    id_jornada    INT NOT NULL REFERENCES jornada(id_jornada),
    id_campus     INT NOT NULL REFERENCES campus(id_campus),
    num_paralelos INT NOT NULL CHECK (num_paralelos > 0),
    cupo          INT NOT NULL CHECK (cupo > 0)
);

CREATE TABLE paralelo (
    id_paralelo SERIAL PRIMARY KEY,
    id_demanda  INT NOT NULL REFERENCES demanda(id_demanda),
    codigo      VARCHAR(10) NOT NULL,
    cupo        INT NOT NULL CHECK (cupo > 0)
);

-- ---------- Horarios ----------
CREATE TABLE horario (
    id_horario  SERIAL PRIMARY KEY,
    id_periodo  INT NOT NULL REFERENCES periodo_academico(id_periodo),
    id_carrera  INT NOT NULL REFERENCES carrera(id_carrera),
    version     INT NOT NULL DEFAULT 1,
    estado      VARCHAR(20) NOT NULL DEFAULT 'Borrador'
                CHECK (estado IN ('Borrador','En revisión','Aprobado','Publicado','Rechazado')),
    observacion TEXT,
    UNIQUE (id_periodo, id_carrera, version)
);

CREATE TABLE asignacion_horario (
    id_asignacion SERIAL PRIMARY KEY,
    id_horario    INT NOT NULL REFERENCES horario(id_horario),
    id_paralelo   INT NOT NULL REFERENCES paralelo(id_paralelo),
    id_docente    INT NOT NULL REFERENCES docente(id_docente),
    id_recurso    INT NOT NULL REFERENCES recurso(id_recurso),
    dia_semana    SMALLINT NOT NULL CHECK (dia_semana BETWEEN 1 AND 7),
    hora_inicio   TIME NOT NULL,
    hora_fin      TIME NOT NULL,
    CHECK (hora_inicio < hora_fin)
);
-- Regla de integridad (RF11): no se permiten choques de docente, aula o paralelo
-- en la misma franja. Se valida en la lógica de negocio (motor de horarios) y,
-- opcionalmente, con restricciones EXCLUDE (extensión btree_gist).

-- ---------- Seguridad y auditoría ----------
CREATE TABLE usuario (
    id_usuario    SERIAL PRIMARY KEY,
    id_docente    INT REFERENCES docente(id_docente),   -- opcional
    username      VARCHAR(60)  NOT NULL UNIQUE,
    hash_password VARCHAR(255) NOT NULL,                -- bcrypt (RNF01)
    estado        VARCHAR(15)  NOT NULL DEFAULT 'Activo'
);

CREATE TABLE rol (
    id_rol  SERIAL PRIMARY KEY,
    nombre  VARCHAR(40) NOT NULL UNIQUE   -- Administrador, Coordinador, Director, Docente, Estudiante, Talento Humano
);

CREATE TABLE usuario_rol (
    id_usuario INT NOT NULL REFERENCES usuario(id_usuario),
    id_rol     INT NOT NULL REFERENCES rol(id_rol),
    PRIMARY KEY (id_usuario, id_rol)
);

CREATE TABLE auditoria (
    id_auditoria SERIAL PRIMARY KEY,
    id_usuario   INT REFERENCES usuario(id_usuario),
    fecha_hora   TIMESTAMP NOT NULL DEFAULT NOW(),
    entidad      VARCHAR(60) NOT NULL,
    accion       VARCHAR(20) NOT NULL,    -- CREAR, MODIFICAR, ELIMINAR
    detalle      TEXT
);

-- ---------- Datos iniciales ----------
INSERT INTO rol (nombre) VALUES
 ('Administrador'), ('Coordinador académico'), ('Director de carrera'),
 ('Docente'), ('Estudiante'), ('Talento Humano');
