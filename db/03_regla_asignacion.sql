-- =====================================================================
-- SIPAD – Sistema de Planificación Académica y Asignación Docente
-- Esquema de base de datos (PostgreSQL) – derivado del diagrama
-- entidad-relación del Documento Visión (Sprint 1, Figura 3).
-- Responsable del módulo: Alejandro Salgado (Arquitectura y BD)
-- =====================================================================

-- ---------- Tabla de Reglas de Asignacion ----------
CREATE TABLE regla_asignacion (
    id_reglaasignacion SERIAL PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    tipo VARCHAR(50) NOT NULL CHECK (tipo IN ('PRIORIDAD', 'RESTRICCION')),
    id_periodo INT NULL REFERENCES periodo_academico(id_periodo),
    id_carrera INT NULL REFERENCES carrera(id_carrera),
    tipo_valor VARCHAR(20) NOT NULL CHECK (tipo_valor IN ('ENTERO', 'BOOLEANO','TEXTO','LISTA')),
    valor VARCHAR(1000) NOT NULL,
    activa BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE NULLS NOT DISTINCT (nombre, id_periodo, id_carrera)
);

INSERT INTO regla_asignacion (
    nombre,
    tipo,
    id_periodo,
    id_carrera,
    tipo_valor,
    valor,
    activa
) VALUES
(
    'Duración de hora académica continuas por docente',
    'RESTRICCION',
    NULL, -- Aplica a todos los periodos
    NULL, -- Aplica a todas las carreras
    'ENTERO',
    '2',
    TRUE
),
(
    'Pausa mínima en minutos',
    'RESTRICCION',
    NULL, -- Aplica a todos los periodos
    NULL, -- Aplica a todas las carreras
    'ENTERO',
    '15',
    TRUE
),
(
    'Máximo de horas continuas',
    'RESTRICCION',
    NULL, -- Aplica a todos los periodos
    NULL, -- Aplica a todas las carreras
    'ENTERO',
    '5',
    TRUE
)
ON CONFLICT (nombre, id_periodo, id_carrera) DO NOTHING;
