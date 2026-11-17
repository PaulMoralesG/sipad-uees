# Guía para probar los scripts de base de datos

Esta guía explica cómo validar los scripts de la carpeta `db/` antes de pedir la revisión de QA. Aplica a todo el equipo, no solo a quien los escribe.

## Reglas básicas

- Probar siempre en una base **local**. Nunca sobre la base compartida.
- El script `00_reset_destructivo.sql` borra todo. Se usa solo en local, a propósito, y nunca en una base con datos que importen.
- Un script de creación debe poder ejecutarse dos veces sin dar error y sin borrar datos (`CREATE TABLE IF NOT EXISTS`, `INSERT ... ON CONFLICT`).

## Qué necesitas

- PostgreSQL 16 instalado en tu equipo, con `psql` disponible en la terminal.
- La rama del PR descargada: `git checkout nombre-de-la-rama`.

## Pasos en tu equipo

1. Entra a la carpeta `db`.
2. Ejecuta `ejecutar.bat`. Corre en orden el `01` (rol, base y permisos), el `02` (tablas y datos base) y los demás scripts numerados. Te pedirá las contraseñas de `postgres` y de `sipad_user`.
3. Conéctate con `psql -U sipad_user -d sipad` y revisa:
   - `\dt` para ver las tablas.
   - `\d nombre_tabla` para ver columnas, claves y restricciones.
   - Un `SELECT` sobre las tablas con datos iniciales, para confirmar que quedaron cargados.
4. Vuelve a ejecutar los scripts `02` en adelante. No debe haber errores, datos duplicados ni datos perdidos.
5. Si algo falla, corrige el script y repite desde el paso 2, usando el `00` para empezar de cero.

## Validación automática en GitHub (Actions)

Cada vez que un PR cambia algo dentro de `db/`, GitHub ejecuta el flujo **Validar scripts de base de datos**:

- Levanta un PostgreSQL 16 limpio.
- Corre el `01` y luego los scripts `02` en adelante, dos veces cada uno.
- Muestra las tablas creadas.

El resultado aparece al final del PR:

- ✅ Todo salió bien.
- ❌ Falló. Entra a *Details*, abre el paso en rojo y lee el mensaje de error. Casi siempre indica el script y la línea.

Esta validación ayuda, pero no reemplaza tus pruebas locales ni la revisión de QA: comprueba que los scripts se ejecuten y se puedan repetir, no que el diseño sea el correcto.

## Antes de pedir la revisión

- [ ] Probé en una base local limpia.
- [ ] Ejecuté los scripts dos veces y no hubo errores ni pérdida de datos.
- [ ] El check de GitHub Actions está en verde.
- [ ] El mensaje del commit lleva el código de Jira con guion, por ejemplo `SIPAD-51`.
- [ ] Dejé en la tarea de Jira un comentario con el enlace al PR.

Después de esto, Alejandro (QA) revisa y Paúl (Scrum Master) aprueba.
