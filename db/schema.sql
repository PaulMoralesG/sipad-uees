-- =====================================================================
-- SIPAD – Sistema de Planificación Académica y Asignación Docente
-- Esquema de base de datos (PostgreSQL) – derivado del diagrama
-- entidad-relación del Documento Visión (Sprint 1, Figura 3).
-- Responsable del módulo: Alejandro Salgado (Arquitectura y BD)
-- =====================================================================

-- ---------- Eliminación de tablas si existen (orden inverso de dependencias) ----------
DROP TABLE IF EXISTS auditoria CASCADE;
DROP TABLE IF EXISTS usuario_rol CASCADE;
DROP TABLE IF EXISTS usuario CASCADE;
DROP TABLE IF EXISTS rol CASCADE;
DROP TABLE IF EXISTS asignacion_horario CASCADE;
DROP TABLE IF EXISTS horario CASCADE;
DROP TABLE IF EXISTS paralelo CASCADE;
DROP TABLE IF EXISTS demanda CASCADE;
DROP TABLE IF EXISTS recurso_tipo_uso CASCADE;
DROP TABLE IF EXISTS tipo_uso CASCADE;
DROP TABLE IF EXISTS recurso CASCADE;
DROP TABLE IF EXISTS disponibilidad_docente CASCADE;
DROP TABLE IF EXISTS docente_valor_hora CASCADE;
DROP TABLE IF EXISTS docente_curso CASCADE;
DROP TABLE IF EXISTS docente_campus CASCADE;
DROP TABLE IF EXISTS docente CASCADE;
DROP TABLE IF EXISTS periodo_academico CASCADE;
DROP TABLE IF EXISTS jornada CASCADE;
DROP TABLE IF EXISTS plan_estudio_curso CASCADE;
DROP TABLE IF EXISTS curso CASCADE;
DROP TABLE IF EXISTS plan_estudio CASCADE;
DROP TABLE IF EXISTS campus CASCADE;
DROP TABLE IF EXISTS carrera CASCADE;
DROP TABLE IF EXISTS departamento CASCADE;
DROP TABLE IF EXISTS facultad CASCADE;
DROP TABLE IF EXISTS institucion CASCADE;

-- ---------- Estructura institucional ----------
CREATE TABLE IF NOT EXISTS institucion (
    id_institucion  SERIAL PRIMARY KEY,
    nombre          VARCHAR(150) NOT NULL,
    ruc             VARCHAR(13)  UNIQUE,
    direccion       VARCHAR(200)
);

CREATE TABLE IF NOT EXISTS facultad (
    id_facultad     SERIAL PRIMARY KEY,
    id_institucion  INT NOT NULL REFERENCES institucion(id_institucion),
    codigo          VARCHAR(20)  NOT NULL UNIQUE,
    nombre          VARCHAR(150) NOT NULL
);

CREATE TABLE IF NOT EXISTS departamento (
    id_departamento SERIAL PRIMARY KEY,
    id_facultad     INT NOT NULL REFERENCES facultad(id_facultad),
    nombre          VARCHAR(150) NOT NULL
);

CREATE TABLE IF NOT EXISTS carrera (
    id_carrera      SERIAL PRIMARY KEY,
    id_facultad     INT NOT NULL REFERENCES facultad(id_facultad),
    codigo          VARCHAR(20)  NOT NULL UNIQUE,
    nombre          VARCHAR(150) NOT NULL,
    modalidad       VARCHAR(30)  NOT NULL DEFAULT 'Presencial'
);

CREATE TABLE IF NOT EXISTS campus (
    id_campus       SERIAL PRIMARY KEY,
    id_institucion  INT NOT NULL REFERENCES institucion(id_institucion),
    nombre          VARCHAR(100) NOT NULL,
    ciudad          VARCHAR(80)
);

-- ---------- Oferta académica ----------
CREATE TABLE IF NOT EXISTS plan_estudio (
    id_plan         SERIAL PRIMARY KEY,
    id_carrera      INT NOT NULL REFERENCES carrera(id_carrera),
    codigo          VARCHAR(20) NOT NULL UNIQUE,
    anio_vigencia   INT NOT NULL,
    estado          VARCHAR(20) NOT NULL DEFAULT 'Vigente'
);

CREATE TABLE IF NOT EXISTS curso (
    id_curso          SERIAL PRIMARY KEY,
    codigo            VARCHAR(20)  NOT NULL UNIQUE,
    nombre            VARCHAR(150) NOT NULL,
    creditos          INT NOT NULL CHECK (creditos > 0),
    horas_teoria      INT NOT NULL DEFAULT 0 CHECK (horas_teoria >= 0),
    horas_practica    INT NOT NULL DEFAULT 0 CHECK (horas_practica >= 0),
    horas_laboratorio INT NOT NULL DEFAULT 0 CHECK (horas_laboratorio >= 0)
);

CREATE TABLE IF NOT EXISTS plan_estudio_curso (
    id_plan   INT NOT NULL REFERENCES plan_estudio(id_plan),
    id_curso  INT NOT NULL REFERENCES curso(id_curso),
    nivel     INT NOT NULL CHECK (nivel > 0),
    PRIMARY KEY (id_plan, id_curso)
);

CREATE TABLE IF NOT EXISTS jornada (
    id_jornada  SERIAL PRIMARY KEY,
    nombre      VARCHAR(40) NOT NULL,          -- Matutina, Vespertina, Nocturna, Fin de semana
    hora_inicio TIME NOT NULL,
    hora_fin    TIME NOT NULL,
    CHECK (hora_inicio < hora_fin)
);

CREATE TABLE IF NOT EXISTS periodo_academico (
    id_periodo                 SERIAL PRIMARY KEY,
    codigo                     VARCHAR(20) NOT NULL UNIQUE,
    fecha_inicio               DATE NOT NULL,
    fecha_fin                  DATE NOT NULL,
    fecha_limite_disponibilidad DATE,
    estado                     VARCHAR(20) NOT NULL DEFAULT 'Planificación',
    CHECK (fecha_inicio < fecha_fin)
);

-- ---------- Docentes ----------
CREATE TABLE IF NOT EXISTS docente (
    id_docente      SERIAL PRIMARY KEY,
    id_departamento INT NOT NULL REFERENCES departamento(id_departamento),
    cedula          VARCHAR(10)  NOT NULL UNIQUE,
    nombres         VARCHAR(150) NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    tipo_contrato   VARCHAR(30)  NOT NULL,
    carga_maxima    INT NOT NULL CHECK (carga_maxima > 0)   -- horas semanales
);

CREATE TABLE IF NOT EXISTS docente_campus (
    id_docente INT NOT NULL REFERENCES docente(id_docente),
    id_campus  INT NOT NULL REFERENCES campus(id_campus),
    PRIMARY KEY (id_docente, id_campus)
);

CREATE TABLE IF NOT EXISTS docente_curso (
    id_docente INT NOT NULL REFERENCES docente(id_docente),
    id_curso   INT NOT NULL REFERENCES curso(id_curso),
    prioridad  INT NOT NULL DEFAULT 1,
    PRIMARY KEY (id_docente, id_curso)
);

CREATE TABLE IF NOT EXISTS docente_valor_hora (
    id_docente  INT NOT NULL REFERENCES docente(id_docente),
    id_periodo  INT NOT NULL REFERENCES periodo_academico(id_periodo),
    valor_hora  NUMERIC(8,2) NOT NULL CHECK (valor_hora >= 0),
    evaluacion  NUMERIC(5,2),
    PRIMARY KEY (id_docente, id_periodo)
);

CREATE TABLE IF NOT EXISTS disponibilidad_docente (
    id_disponibilidad SERIAL PRIMARY KEY,
    id_docente        INT NOT NULL REFERENCES docente(id_docente),
    id_periodo        INT NOT NULL REFERENCES periodo_academico(id_periodo),
    dia_semana        SMALLINT NOT NULL CHECK (dia_semana BETWEEN 1 AND 7),
    hora_inicio       TIME NOT NULL,
    hora_fin          TIME NOT NULL,
    CHECK (hora_inicio < hora_fin)
);

-- ---------- Recursos físicos ----------
CREATE TABLE IF NOT EXISTS recurso (
    id_recurso SERIAL PRIMARY KEY,
    id_campus  INT NOT NULL REFERENCES campus(id_campus),
    codigo     VARCHAR(20) NOT NULL,
    capacidad  INT NOT NULL CHECK (capacidad > 0),
    UNIQUE (id_campus, codigo)
);

CREATE TABLE IF NOT EXISTS tipo_uso (
    id_tipo_uso SERIAL PRIMARY KEY,
    nombre      VARCHAR(60) NOT NULL UNIQUE   -- Teoría, Laboratorio de cómputo, Auditorio...
);

CREATE TABLE IF NOT EXISTS recurso_tipo_uso (
    id_recurso  INT NOT NULL REFERENCES recurso(id_recurso),
    id_tipo_uso INT NOT NULL REFERENCES tipo_uso(id_tipo_uso),
    PRIMARY KEY (id_recurso, id_tipo_uso)
);

-- ---------- Demanda y paralelos ----------
CREATE TABLE IF NOT EXISTS demanda (
    id_demanda    SERIAL PRIMARY KEY,
    id_periodo    INT NOT NULL REFERENCES periodo_academico(id_periodo),
    id_curso      INT NOT NULL REFERENCES curso(id_curso),
    id_carrera    INT NOT NULL REFERENCES carrera(id_carrera),
    id_jornada    INT NOT NULL REFERENCES jornada(id_jornada),
    id_campus     INT NOT NULL REFERENCES campus(id_campus),
    num_paralelos INT NOT NULL CHECK (num_paralelos > 0),
    cupo          INT NOT NULL CHECK (cupo > 0)
);

CREATE TABLE IF NOT EXISTS paralelo (
    id_paralelo SERIAL PRIMARY KEY,
    id_demanda  INT NOT NULL REFERENCES demanda(id_demanda),
    codigo      VARCHAR(10) NOT NULL,
    cupo        INT NOT NULL CHECK (cupo > 0)
);

-- ---------- Horarios ----------
CREATE TABLE IF NOT EXISTS horario (
    id_horario  SERIAL PRIMARY KEY,
    id_periodo  INT NOT NULL REFERENCES periodo_academico(id_periodo),
    id_carrera  INT NOT NULL REFERENCES carrera(id_carrera),
    version     INT NOT NULL DEFAULT 1,
    estado      VARCHAR(20) NOT NULL DEFAULT 'Borrador'
                CHECK (estado IN ('Borrador','En revisión','Aprobado','Publicado','Rechazado')),
    observacion TEXT,
    UNIQUE (id_periodo, id_carrera, version)
);

CREATE TABLE IF NOT EXISTS asignacion_horario (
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

-- ---------- Seguridad y auditoría ----------
CREATE TABLE IF NOT EXISTS usuario (
    id_usuario    SERIAL PRIMARY KEY,
    id_docente    INT REFERENCES docente(id_docente),   -- opcional
    username      VARCHAR(60)  NOT NULL UNIQUE,
    hash_password VARCHAR(255) NOT NULL,                -- bcrypt (RNF01)
    estado        VARCHAR(15)  NOT NULL DEFAULT 'Activo'
);

CREATE TABLE IF NOT EXISTS rol (
    id_rol  SERIAL PRIMARY KEY,
    nombre  VARCHAR(40) NOT NULL UNIQUE   -- Administrador, Coordinador, Director, Docente, Estudiante, Talento Humano
);

CREATE TABLE IF NOT EXISTS usuario_rol (
    id_usuario INT NOT NULL REFERENCES usuario(id_usuario),
    id_rol     INT NOT NULL REFERENCES rol(id_rol),
    PRIMARY KEY (id_usuario, id_rol)
);

CREATE TABLE IF NOT EXISTS auditoria (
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