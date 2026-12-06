-- =====================================================================
-- SIPAD – Creación de rol, base de datos y permisos (PostgreSQL 14+)
-- Ejecutar con un superusuario (ej. postgres).
-- =====================================================================

-- ---------------------------------------------------------------------
-- FASE A: Ejecutar conectado a la base administrativa "postgres"
-- ---------------------------------------------------------------------

-- 1. Crear el rol de aplicación si no existe
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'sipad_user') THEN
        CREATE ROLE sipad_user WITH
            LOGIN
            PASSWORD 'CambiarPorPasswordSeguro_2026!'
            NOSUPERUSER
            CREATEDB       -- Necesario en desarrollo/QA para "python manage.py test"
            NOCREATEROLE
            NOREPLICATION;
    END IF;
END
$$;

-- 2. Crear la base de datos (ejecutar fuera de bloques transaccionales BEGIN/COMMIT)
-- Nota: Si la BD ya existe, omitir esta sentencia.
CREATE DATABASE sipad
    WITH
    OWNER = sipad_user
    TEMPLATE = template0
    ENCODING = 'UTF8'
    CONNECTION LIMIT = -1;

COMMENT ON DATABASE sipad IS 'Base de datos del Sistema de Planificación Académica y Asignación Docente (SIPAD)';

-- ---------------------------------------------------------------------
-- FASE B: Conectarse a la base de datos "sipad" antes de continuar
-- En psql:  \c sipad
-- En pgAdmin: Abrir Query Tool directamente sobre la base "sipad"
-- ---------------------------------------------------------------------
\c sipad

-- 3. Asegurar esquema public y privilegios de creación/uso
CREATE SCHEMA IF NOT EXISTS public AUTHORIZATION pg_database_owner;

GRANT USAGE, CREATE ON SCHEMA public TO sipad_user;
GRANT ALL PRIVILEGES ON DATABASE sipad TO sipad_user;

-- 4. Privilegios sobre objetos ya existentes (si se ejecuta tras cargar tablas)
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO sipad_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO sipad_user;

-- 5. Privilegios por defecto para objetos futuros creados por postgres o sipad_user
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
    GRANT ALL PRIVILEGES ON TABLES TO sipad_user;

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
    GRANT ALL PRIVILEGES ON SEQUENCES TO sipad_user;

ALTER DEFAULT PRIVILEGES FOR ROLE sipad_user IN SCHEMA public
    GRANT ALL PRIVILEGES ON TABLES TO sipad_user;

ALTER DEFAULT PRIVILEGES FOR ROLE sipad_user IN SCHEMA public
    GRANT ALL PRIVILEGES ON SEQUENCES TO sipad_user;