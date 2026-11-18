-- =====================================================================
-- SIPAD – Sistema de Planificación Académica y Asignación Docente
-- Esquema de base de datos (PostgreSQL) – derivado del diagrama
-- entidad-relación del Documento Visión (Sprint 1, Figura 3).
-- =====================================================================

-- ---------- Tabla de Reglas de Asignacion ----------
CREATE TABLE regla_asignacion (
    codigo VARCHAR(60) PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    tipo VARCHAR(20) NOT NULL CHECK (tipo IN ('PRIORIDAD', 'RESTRICCION')),
    id_periodo INT NULL REFERENCES periodo_academico(id_periodo),
    id_carrera INT NULL REFERENCES carrera(id_carrera),
    tipo_valor VARCHAR(10) NOT NULL CHECK (tipo_valor IN ('ENTERO', 'BOOLEANO','TEXTO','LISTA')),
    valor TEXT NOT NULL,
	unidad VARCHAR(30) NOT NULL,
	descripcion TEXT NOT NULL,
    activa BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE NULLS NOT DISTINCT (nombre, id_periodo, id_carrera)
);

INSERT INTO regla_asignacion (
    codigo,
    nombre,
    tipo,
    id_periodo,
    id_carrera,
    tipo_valor,
    valor,
	unidad,
	descripcion,
    activa
) VALUES
(
    'DURACION_HORA_ACADEMICA',
    'Duración de hora académica continuas por docente',
    'RESTRICCION',
    NULL, -- Aplica a todos los periodos
    NULL, -- Aplica a todas las carreras
    'ENTERO',
    '60',
	'minutos',
	'Regla donde se especifica el valor de la duración de hora académica continuas por docente',	
    TRUE
),
(
    'PAUSA_MINIMA',
    'Pausa mínima en minutos',
    'RESTRICCION',
    NULL, -- Aplica a todos los periodos
    NULL, -- Aplica a todas las carreras
    'ENTERO',
    '15',
	'minutos',
	'Regla donde se especifica el valor de la pausa mínima en minutos',
    TRUE
),
(
    'MAX_HORAS_CONTINUAS',
    'Máximo de horas continuas',
    'RESTRICCION',
    NULL, -- Aplica a todos los periodos
    NULL, -- Aplica a todas las carreras
    'ENTERO',
    '4',
	'horas académicas',
	'Regla donde se especifica el valor del máximo de horas continuas',	
    TRUE
)
ON CONFLICT (nombre, id_periodo, id_carrera) DO NOTHING;
