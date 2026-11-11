-- =====================================================================
-- SIPAD – Sistema de Planificación Académica y Asignación Docente
-- Esquema de base de datos (PostgreSQL) – derivado del diagrama
-- entidad-relación del Documento Visión (Sprint 1, Figura 3).
-- Responsable del módulo: Alejandro Salgado (Arquitectura y BD)
-- =====================================================================

-- ---------- Eliminación de tabla si existe  ----------
DROP TABLE IF EXISTS regla_asignacion CASCADE;

-- ---------- Tabla de Reglas de Asignacion ----------
CREATE TABLE regla_asignacion (
    id_reglaasignacion SERIAL PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    tipo VARCHAR(50) NOT NULL CHECK (tipo IN ('PRIORIDAD', 'RESTRICCION')),
    id_periodo INT NOT NULL REFERENCES periodo_academico(id_periodo),
    id_carrera INT NOT NULL REFERENCES carrera(id_carrera),
    tipo_valor VARCHAR(20) NOT NULL CHECK (tipo_valor IN ('ENTERO', 'BOOLEANO','LISTA')),
    valor VARCHAR(100) NOT NULL,
    activa BOOLEAN NOT NULL DEFAULT TRUE,
	UNIQUE (nombre, id_periodo, id_carrera)
);