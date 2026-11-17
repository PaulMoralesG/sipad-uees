-- =====================================================================
-- SIPAD – Sistema de Planificación Académica y Asignación Docente
-- Esquema de base de datos idempotente (PostgreSQL + Django ORM)
-- =====================================================================

BEGIN;

-- ---------- Estructura institucional ----------
CREATE TABLE IF NOT EXISTS institucion (
    id_institucion  SERIAL PRIMARY KEY,
    nombre          VARCHAR(150) NOT NULL,
    ruc             VARCHAR(13)  UNIQUE,
    direccion       VARCHAR(200)
);

CREATE TABLE IF NOT EXISTS facultad (
    id_facultad     SERIAL PRIMARY KEY,
    id_institucion  INT NOT NULL REFERENCES institucion(id_institucion) ON DELETE RESTRICT,
    codigo          VARCHAR(20)  NOT NULL UNIQUE,
    nombre          VARCHAR(150) NOT NULL
);

CREATE TABLE IF NOT EXISTS departamento (
    id_departamento SERIAL PRIMARY KEY,
    id_facultad     INT NOT NULL REFERENCES facultad(id_facultad) ON DELETE RESTRICT,
    nombre          VARCHAR(150) NOT NULL
);

CREATE TABLE IF NOT EXISTS carrera (
    id_carrera      SERIAL PRIMARY KEY,
    id_facultad     INT NOT NULL REFERENCES facultad(id_facultad) ON DELETE RESTRICT,
    codigo          VARCHAR(20)  NOT NULL UNIQUE,
    nombre          VARCHAR(150) NOT NULL,
    modalidad       VARCHAR(30)  NOT NULL DEFAULT 'Presencial'
);

CREATE TABLE IF NOT EXISTS campus (
    id_campus       SERIAL PRIMARY KEY,
    id_institucion  INT NOT NULL REFERENCES institucion(id_institucion) ON DELETE RESTRICT,
    nombre          VARCHAR(100) NOT NULL,
    ciudad          VARCHAR(80)
);

-- ---------- Oferta académica ----------
CREATE TABLE IF NOT EXISTS plan_estudio (
    id_plan         SERIAL PRIMARY KEY,
    id_carrera      INT NOT NULL REFERENCES carrera(id_carrera) ON DELETE RESTRICT,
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
    id_plan_curso SERIAL PRIMARY KEY,
    id_plan       INT NOT NULL REFERENCES plan_estudio(id_plan) ON DELETE CASCADE,
    id_curso      INT NOT NULL REFERENCES curso(id_curso) ON DELETE RESTRICT,
    nivel         INT NOT NULL CHECK (nivel > 0),
    UNIQUE (id_plan, id_curso)
);

CREATE TABLE IF NOT EXISTS jornada (
    id_jornada  SERIAL PRIMARY KEY,
    nombre      VARCHAR(40) NOT NULL UNIQUE,
    hora_inicio TIME NOT NULL,
    hora_fin    TIME NOT NULL,
    CHECK (hora_inicio < hora_fin)
);

CREATE TABLE IF NOT EXISTS periodo_academico (
    id_periodo                  SERIAL PRIMARY KEY,
    codigo                      VARCHAR(20) NOT NULL UNIQUE,
    fecha_inicio                DATE NOT NULL,
    fecha_fin                   DATE NOT NULL,
    fecha_limite_disponibilidad DATE,
    estado                      VARCHAR(20) NOT NULL DEFAULT 'Planificación',
    CHECK (fecha_inicio < fecha_fin)
);

-- ---------- Docentes ----------
CREATE TABLE IF NOT EXISTS docente (
    id_docente      SERIAL PRIMARY KEY,
    id_departamento INT NOT NULL REFERENCES departamento(id_departamento) ON DELETE RESTRICT,
    cedula          VARCHAR(10)  NOT NULL UNIQUE,
    nombres         VARCHAR(150) NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    tipo_contrato   VARCHAR(30)  NOT NULL,
    carga_maxima    INT NOT NULL CHECK (carga_maxima > 0)
);

CREATE TABLE IF NOT EXISTS docente_campus (
    id_docente_campus SERIAL PRIMARY KEY,
    id_docente        INT NOT NULL REFERENCES docente(id_docente) ON DELETE CASCADE,
    id_campus         INT NOT NULL REFERENCES campus(id_campus) ON DELETE CASCADE,
    UNIQUE (id_docente, id_campus)
);

CREATE TABLE IF NOT EXISTS docente_curso (
    id_docente_curso SERIAL PRIMARY KEY,
    id_docente       INT NOT NULL REFERENCES docente(id_docente) ON DELETE CASCADE,
    id_curso         INT NOT NULL REFERENCES curso(id_curso) ON DELETE CASCADE,
    prioridad        INT NOT NULL DEFAULT 1,
    UNIQUE (id_docente, id_curso)
);

CREATE TABLE IF NOT EXISTS docente_valor_hora (
    id_docente_valor SERIAL PRIMARY KEY,
    id_docente       INT NOT NULL REFERENCES docente(id_docente) ON DELETE CASCADE,
    id_periodo       INT NOT NULL REFERENCES periodo_academico(id_periodo) ON DELETE CASCADE,
    valor_hora       NUMERIC(8,2) NOT NULL CHECK (valor_hora >= 0),
    evaluacion       NUMERIC(5,2),
    UNIQUE (id_docente, id_periodo)
);

CREATE TABLE IF NOT EXISTS disponibilidad_docente (
    id_disponibilidad SERIAL PRIMARY KEY,
    id_docente        INT NOT NULL REFERENCES docente(id_docente) ON DELETE CASCADE,
    id_periodo        INT NOT NULL REFERENCES periodo_academico(id_periodo) ON DELETE CASCADE,
    dia_semana        SMALLINT NOT NULL CHECK (dia_semana BETWEEN 1 AND 7),
    hora_inicio       TIME NOT NULL,
    hora_fin          TIME NOT NULL,
    CHECK (hora_inicio < hora_fin)
);

-- ---------- Recursos físicos ----------
CREATE TABLE IF NOT EXISTS recurso (
    id_recurso SERIAL PRIMARY KEY,
    id_campus  INT NOT NULL REFERENCES campus(id_campus) ON DELETE RESTRICT,
    codigo     VARCHAR(20) NOT NULL,
    capacidad  INT NOT NULL CHECK (capacidad > 0),
    UNIQUE (id_campus, codigo)
);

CREATE TABLE IF NOT EXISTS tipo_uso (
    id_tipo_uso SERIAL PRIMARY KEY,
    nombre      VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS recurso_tipo_uso (
    id_recurso_tipo SERIAL PRIMARY KEY,
    id_recurso      INT NOT NULL REFERENCES recurso(id_recurso) ON DELETE CASCADE,
    id_tipo_uso     INT NOT NULL REFERENCES tipo_uso(id_tipo_uso) ON DELETE RESTRICT,
    UNIQUE (id_recurso, id_tipo_uso)
);

-- ---------- Demanda y paralelos ----------
CREATE TABLE IF NOT EXISTS demanda (
    id_demanda    SERIAL PRIMARY KEY,
    id_periodo    INT NOT NULL REFERENCES periodo_academico(id_periodo) ON DELETE RESTRICT,
    id_curso      INT NOT NULL REFERENCES curso(id_curso) ON DELETE RESTRICT,
    id_carrera    INT NOT NULL REFERENCES carrera(id_carrera) ON DELETE RESTRICT,
    id_jornada    INT NOT NULL REFERENCES jornada(id_jornada) ON DELETE RESTRICT,
    id_campus     INT NOT NULL REFERENCES campus(id_campus) ON DELETE RESTRICT,
    num_paralelos INT NOT NULL CHECK (num_paralelos > 0),
    cupo          INT NOT NULL CHECK (cupo > 0)
);

CREATE TABLE IF NOT EXISTS paralelo (
    id_paralelo SERIAL PRIMARY KEY,
    id_demanda  INT NOT NULL REFERENCES demanda(id_demanda) ON DELETE CASCADE,
    codigo      VARCHAR(10) NOT NULL,
    cupo        INT NOT NULL CHECK (cupo > 0),
    UNIQUE (id_demanda, codigo)
);

-- ---------- Horarios ----------
CREATE TABLE IF NOT EXISTS horario (
    id_horario  SERIAL PRIMARY KEY,
    id_periodo  INT NOT NULL REFERENCES periodo_academico(id_periodo) ON DELETE RESTRICT,
    id_carrera  INT NOT NULL REFERENCES carrera(id_carrera) ON DELETE RESTRICT,
    version     INT NOT NULL DEFAULT 1,
    estado      VARCHAR(20) NOT NULL DEFAULT 'Borrador'
                CHECK (estado IN ('Borrador','En revisión','Aprobado','Publicado','Rechazado')),
    observacion TEXT,
    UNIQUE (id_periodo, id_carrera, version)
);

CREATE TABLE IF NOT EXISTS asignacion_horario (
    id_asignacion SERIAL PRIMARY KEY,
    id_horario    INT NOT NULL REFERENCES horario(id_horario) ON DELETE CASCADE,
    id_paralelo   INT NOT NULL REFERENCES paralelo(id_paralelo) ON DELETE CASCADE,
    id_docente    INT NOT NULL REFERENCES docente(id_docente) ON DELETE RESTRICT,
    id_recurso    INT NOT NULL REFERENCES recurso(id_recurso) ON DELETE RESTRICT,
    dia_semana    SMALLINT NOT NULL CHECK (dia_semana BETWEEN 1 AND 7),
    hora_inicio   TIME NOT NULL,
    hora_fin      TIME NOT NULL,
    CHECK (hora_inicio < hora_fin)
);

-- ---------- Seguridad y auditoría (alineado con Django AbstractUser) ----------
CREATE TABLE IF NOT EXISTS usuario (
    id_usuario   SERIAL PRIMARY KEY,
    id_docente   INT UNIQUE REFERENCES docente(id_docente) ON DELETE SET NULL,
    password     VARCHAR(255) NOT NULL,                -- Soporta BCryptPasswordHasher (RNF01)
    last_login   TIMESTAMPTZ,
    is_superuser BOOLEAN      NOT NULL DEFAULT FALSE,
    username     VARCHAR(60)  NOT NULL UNIQUE,
    first_name   VARCHAR(150) NOT NULL DEFAULT '',
    last_name    VARCHAR(150) NOT NULL DEFAULT '',
    email        VARCHAR(120) NOT NULL UNIQUE,
    is_staff     BOOLEAN      NOT NULL DEFAULT FALSE,
    is_active    BOOLEAN      NOT NULL DEFAULT TRUE,
    date_joined  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    estado       VARCHAR(15)  NOT NULL DEFAULT 'Activo'
);

CREATE TABLE IF NOT EXISTS rol (
    id_rol  SERIAL PRIMARY KEY,
    nombre  VARCHAR(40) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS usuario_rol (
    id_usuario_rol SERIAL PRIMARY KEY,
    id_usuario     INT NOT NULL REFERENCES usuario(id_usuario) ON DELETE CASCADE,
    id_rol         INT NOT NULL REFERENCES rol(id_rol) ON DELETE RESTRICT,
    UNIQUE (id_usuario, id_rol)
);

CREATE TABLE IF NOT EXISTS auditoria (
    id_auditoria SERIAL PRIMARY KEY,
    id_usuario   INT REFERENCES usuario(id_usuario) ON DELETE SET NULL,
    fecha_hora   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    entidad      VARCHAR(60) NOT NULL,
    accion       VARCHAR(20) NOT NULL,
    detalle      TEXT
);

-- ---------- Datos iniciales idempotentes ----------
INSERT INTO rol (nombre) VALUES
    ('Administrador'),
    ('Coordinador académico'),
    ('Director de carrera'),
    ('Docente'),
    ('Estudiante'),
    ('Talento Humano')
ON CONFLICT (nombre) DO NOTHING;

COMMIT;