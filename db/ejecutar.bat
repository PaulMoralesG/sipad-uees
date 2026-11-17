@echo off
echo Paso 1: Crear rol, base de datos y permisos
psql -U postgres -f 01_init_db_permisos.sql

echo Paso 2: Crear tablas y datos semilla (idempotente)
psql -U sipad_user -d sipad -f 02_esquema_sipad.sql

echo Paso 3: Crear tablas y datos semilla (idempotente)
psql -U sipad_user -d sipad -f 03_regla_asignacion.sql

echo Paso 4: Generar tablas internas de Django (sesiones, admin, contenttypes)
python manage.py migrate

pause