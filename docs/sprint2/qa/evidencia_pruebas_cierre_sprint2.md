# Evidencia de pruebas al cierre del Sprint 2

**Fecha:** 20/11/2026 · **Rama:** `develop` (commit de código `f977b73`) · **Ejecutó:** Paúl Morales (revisión independiente de SIPAD-49)
**Entorno:** Python 3.13, Django 5.2.19, PostgreSQL 16.15 en una base aislada y desechable

Complementa el plan de pruebas de QA ([plan_pruebas_SIPAD-49.md](plan_pruebas_SIPAD-49.md)) y respalda la Tabla 57 del Documento Visión.

## 1. Controles en SQLite

```text
python manage.py check
System check identified no issues (0 silenced).

python manage.py makemigrations --check --dry-run
No changes detected

python manage.py test --verbosity 2
test_codigo_facultad_unico ................................ ok
test_horas_semanales_del_curso ............................ ok
test_periodo_fechas_validas ............................... ok
test_misma_regla_para_otra_carrera_si_se_permite .......... ok
test_reglas_base_cargadas_por_la_migracion ................ ok
test_unicidad_con_periodo_y_carrera_nulos ................. ok
test_valor_invalido_no_pasa_la_validacion ................. ok
test_valor_se_convierte_segun_el_tipo ..................... ok
test_inicio_requiere_login ................................ ok
test_login_correcto_muestra_inicio ........................ ok
test_roles_creados ........................................ ok
test_distinto_dia_no_choca ................................ ok
test_franjas_contiguas_no_chocan .......................... ok
test_solapamiento_mismo_dia ............................... ok
Ran 14 tests ... OK
```

## 2. Base de datos en PostgreSQL 16 (casos BD-01 a BD-03 del plan)

Variables usadas: `SIPAD_DB_NAME=sipad_qa` sobre un servidor temporal, eliminado al terminar.

| Paso | Resultado |
|---|---|
| `migrate` en una base vacía | Todas las migraciones aplicadas sin errores; 34 tablas en el esquema `public` |
| Reglas base cargadas por la migración | `MAX_HORAS_CONTINUAS = 4` horas académicas · `PAUSA_MINIMA = 15` minutos · `DURACION_HORA_ACADEMICA = 60` minutos |
| Dato de control insertado y `migrate` repetido | «No migrations to apply»; el dato de control sigue presente (1) y las reglas no se duplican (3) |
| `showmigrations --plan` | 0 migraciones sin aplicar |
| `manage.py test` sobre PostgreSQL 16 | 14 de 14 aprobadas |

## 3. Alcance y límites

- Estas pruebas cubren la línea base integrada (seguridad básica, estructura académica, reglas de asignación y utilidad de choques).
- Las pruebas funcionales de HU01–HU06 (login real, bloqueo, recuperación por correo, bitácora y pantallas) se ejecutan en las tareas UT6 del Sprint 3, cuando exista la construcción.
- Los seguimientos de `ejecutar.bat` y la precedencia de reglas quedan en SIPAD-91.
