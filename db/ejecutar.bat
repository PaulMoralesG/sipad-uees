@echo off
setlocal EnableDelayedExpansion

echo =====================================================================
echo SIPAD - Inicializacion y Migracion de Base de Datos (Django)
echo =====================================================================

:: Validar variables de entorno requeridas para PostgreSQL
set "FALTANTES="
if not defined SIPAD_DB_NAME set "FALTANTES=!FALTANTES! SIPAD_DB_NAME"
if not defined SIPAD_DB_USER set "FALTANTES=!FALTANTES! SIPAD_DB_USER"
if not defined SIPAD_DB_PASSWORD set "FALTANTES=!FALTANTES! SIPAD_DB_PASSWORD"
if not defined SIPAD_DB_HOST set "FALTANTES=!FALTANTES! SIPAD_DB_HOST"
if not defined SIPAD_DB_PORT set "FALTANTES=!FALTANTES! SIPAD_DB_PORT"

if defined FALTANTES (
    echo [ERROR] Faltan las siguientes variables de entorno de PostgreSQL:
    echo        !FALTANTES!
    echo.
    echo Sin estas variables, Django usara SQLite por defecto.
    echo Defina las variables en el entorno antes de continuar.
    exit /b 1
)

echo Destino configurado:
echo   Motor   : PostgreSQL
echo   Servidor: !SIPAD_DB_HOST!:!SIPAD_DB_PORT!
echo   Base    : !SIPAD_DB_NAME!
echo   Usuario : !SIPAD_DB_USER!
echo.

echo Paso: Aplicar migraciones (tablas internas de Django, esquema de negocio y datos base)...
python "%~dp0..\src\manage.py" migrate
set "MIGRATE_EXIT_CODE=!errorlevel!"
if not "!MIGRATE_EXIT_CODE!"=="0" (
    echo.
    echo [ERROR] Fallo la ejecucion de migrate. Codigo !MIGRATE_EXIT_CODE!. Verifique la conexion a PostgreSQL.
    exit /b !MIGRATE_EXIT_CODE!
)

echo.
echo [OK] Migraciones aplicadas correctamente en !SIPAD_DB_NAME!.
exit /b 0
