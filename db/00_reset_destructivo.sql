-- =====================================================================
-- SIPAD – Script de reinicio destructivo (SOLO DESARROLLO / PRUEBAS)
-- ADVERTENCIA: Elimina todas las tablas y datos del esquema public.
-- =====================================================================

BEGIN;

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
DROP TABLE IF EXISTS regla_asignacion CASCADE;

COMMIT;