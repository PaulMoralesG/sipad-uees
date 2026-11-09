# SIPAD-46 · Revisión de modelos y diagramas

**Responsable:** Alejandro Salgado · **Revisión:** 09/11/2026 · **Base:** `2b4179a` (`develop`).

## Resultado y alcance

Se revisaron los modelos de `src/academico`, `disponibilidad`, `demanda`, `horarios`, `seguridad` y `auditoria`, sus migraciones, el esquema SQL de referencia y el diagrama anterior. La estructura Django supera las nueve pruebas existentes y no presenta migraciones pendientes de generar. Esto valida la base actual; no acredita la implementación completa de las historias.

La entrega incluye el [diagrama de clases editable](diagrama_clases.drawio), el [E-R editable](diagrama_entidad_relacion.drawio), una [vista general UML](diagramas/clases_00_general.png) y vistas PNG por módulo. Los índices visuales permiten ubicar los detalles; las vistas individuales conservan la legibilidad para el documento y la exposición. El material histórico de Sprint 1 se conserva para que Paúl integre la revisión al documento del examen.

El E-R recoge **26 tablas seleccionadas** de la implementación: 21 modelos del negocio, `auth_user`, `auth_group`, `auth_user_groups` y las dos tablas M:N automáticas del dominio. No es el inventario completo de Django: se omiten tablas internas de sesiones, permisos, content types y log del administrador. Los tipos indicados son tipos de campo Django, no un DDL PostgreSQL ejecutable.

## Convenciones UML

- Clases completas: nombre, atributos con visibilidad/tipo y operaciones con retorno. Cada clase principal incluye operaciones de negocio con la etiqueta `{propuesto}`: son contratos del diseño para la implementación futura. `save(...)` se identifica como operación heredada; `horas_semanales` es una propiedad, no una operación invocable.
- Las cajas grises son referencias a la misma clase detallada en otra vista, sin duplicar entidades.
- Las asociaciones UML usan los verbos de la Figura 3 (`docs/sprint1/modelo_dominio.png`): tiene, ofrece, incluye, registra, dicta, genera, contiene, etc. Para las relaciones adicionales se usan verbos del dominio, como determina o identifica actor. El E-R conserva los nombres de FK para el trabajo técnico. Una FK obligatoria corresponde a `1` en el padre y `0..*` en los hijos; `Auditoria.usuario` permite `0..1`.
- Composición en `Demanda`–`Paralelo` y `Horario`–`AsignacionHorario`: coincide con el ciclo de vida y `CASCADE` de la parte. No todo `CASCADE` se interpreta automáticamente como composición.
- Agregación compartida en `PlanEstudio`–`Curso` y `Recurso`–`TipoUso`: los catálogos pueden existir independientemente. Las cardinalidades M:N se materializan mediante tablas intermedias.
- `PlanEstudioCurso` y `DocenteCurso` se dibujan como **clases de asociación**, con línea discontinua hasta el vínculo entre sus extremos. En el E-R se muestran sus FK y claves únicas reales.
- La vista 09 contiene exclusivamente diseño propuesto: especializaciones conceptuales de Usuario por rol y dependencia de `MotorGeneracion` respecto de disponibilidad y horario. Esas subclases y ese servicio no existen aún en Python. El rol docente no es la entidad académica `Docente`.

## Ajustes para el examen y navegación

La primera página del draw.io es **00 · Vista general**, con las 31 clases y todas las relaciones de las nueve vistas de detalle. Solo muestra nombres para facilitar la exposición. Conserva multiplicidades, clases de asociación, composición, agregación, herencia y dependencias. Las clases propuestas se distinguen de las implementadas y la clase conceptual Usuario se mantiene separada de `User`.

Las operaciones añadidas incluyen `Horario.aprobar()`, `publicar()` y `rechazar()`, `Docente.registrarDisponibilidad()`, `Demanda.generarParalelos()` y `AsignacionHorario.validarChoque()`, con parámetros y retornos en el diagrama. Todas llevan `{propuesto}` porque no están implementadas en el código revisado. Los métodos de Django ya existentes se conservan para comparar diseño e implementación.

| Vista | Clases UML | E-R Django |
|---|---|---|
| 00 · General | [PNG](diagramas/clases_00_general.png) | — |
| 01 · Estructura | [PNG](diagramas/clases_01_estructura.png) | [PNG](diagramas/er_01_estructura.png) |
| 02 · Planes y cursos | [PNG](diagramas/clases_02_oferta.png) | [PNG](diagramas/er_02_oferta.png) |
| 03 · Docentes | [PNG](diagramas/clases_03_docentes.png) | [PNG](diagramas/er_03_docentes.png) |
| 04 · Recursos | [PNG](diagramas/clases_04_recursos.png) | [PNG](diagramas/er_04_recursos.png) |
| 05 · Disponibilidad | [PNG](diagramas/clases_05_disponibilidad.png) | [PNG](diagramas/er_05_disponibilidad.png) |
| 06 · Demanda | [PNG](diagramas/clases_06_demanda.png) | [PNG](diagramas/er_06_demanda.png) |
| 07 · Horarios | [PNG](diagramas/clases_07_horarios.png) | [PNG](diagramas/er_07_horarios.png) |
| 08 · Seguridad | [PNG](diagramas/clases_08_seguridad.png) | [PNG](diagramas/er_08_seguridad.png) |
| 09 · Diseño propuesto | [PNG](diagramas/clases_09_diseno.png) | No crea tablas |

Los archivos de apoyo están en [tools/diagramas](../../tools/diagramas/README.md): generador, exportador, dependencias, inventario JSON, manifiesto y SVG. `docs/sprint2/` conserva los diagramas editables, PNG, esta revisión y las entregas independientes de otras tareas, como el plan QA.

## Diferencias que debe considerar SIPAD-50

| Tema | SQL de referencia / diseño | Implementación Django y decisión de revisión |
|---|---|---|
| Nombres físicos | `institucion`, `periodo_academico`, `id_docente`, etc. | Prefijos de aplicación, nombres de modelo sin separar y PK `id`; las FK usan `<campo>_id`. El E-R nuevo usa los nombres de `_meta`. No ejecutar el SQL histórico para crear tablas paralelas. |
| Claves intermedias | PK compuestas en `plan_estudio_curso`, `docente_curso`, `docente_valor_hora` y M:N | Django usa PK sustituta `id` y restricciones únicas sobre las parejas. Los scripts deben respetar ambas. |
| Seguridad | Tablas propias `usuario`, `rol`, `usuario_rol`; enlace opcional usuario–docente | Se usan `auth.User`, `auth.Group` y `User.groups`. No existe vínculo User–Docente. Definirlo antes del autoservicio docente; no asumir `user.id == docente.id`. |
| Roles | Herencia conceptual solicitada en UML | Se implementan como grupos, sin subclases por rol. La migración crea los seis grupos, pero no les asigna permisos de módulos. Un usuario con grupo no obtiene por ello acceso al administrador (`is_staff` y permisos son independientes). |
| Contraseñas | Comentario SQL menciona bcrypt | No hay `PASSWORD_HASHERS` personalizado. El modelo se delega al sistema de autenticación de Django; los scripts no deben guardar contraseñas en claro ni fabricar hashes distintos. |
| Validaciones | CHECK de horas, fechas, días y valores monetarios | `clean()` comprueba orden de fechas/horas; no se invoca automáticamente mediante `save()`. `choices` y validadores tampoco son por sí solos CHECK de BD. Conservar la validación de formularios y acordar las restricciones de BD en SIPAD-50. |
| Valor hora | SQL exige `valor_hora >= 0` | `DocenteValorHora.valor_hora` carece de `MinValueValidator`/`CheckConstraint`. Registrar la brecha antes de generar el DDL definitivo. |
| Jornadas | HU05 exige franjas sin solapamiento | `Jornada` solo tiene intervalo inicio/fin; no hay relación jornada–período ni catálogo de franjas. `clean()` no busca cruces entre jornadas. La representación y el alcance de esa regla requieren acuerdo con HU05. |
| Recurso requerido | Asignación según tipo de actividad | `Curso` no tiene relación con `TipoUso`; sigue pendiente en SIPAD-52. No inventar esa FK en SIPAD-50. |
| Horario | Evitar choques y respetar disponibilidad/cupo/carga | `AsignacionHorario.clean()` solo valida inicio < fin. El motor actual solo ofrece `se_solapan`; no comprueba elegibilidad, cupo, carga máxima, período común ni conflictos docente/aula/paralelo. Corresponde a las historias del motor. |
| Estados | Flujo de aprobación y publicación | `Horario.estado` es un campo con opciones; no existe aún un servicio que imponga transiciones o permisos. Coordinar con SIPAD-53. |
| Auditoría | Bitácora de cambios | Modelo y administración de lectura, sin señales/middleware o servicio de captura. La inmutabilidad completa también requiere revisar altas y borrados. Pendiente HU19. |

**Decisión:** no se cambian modelos ni se generan migraciones en esta entrega documental. Las diferencias se hacen verificables para que SIPAD-50 y las historias funcionales implementen un único esquema mediante migraciones. Tampoco se ejecutan scripts ni migraciones contra la BD compartida.

## Entrega a Wilson y Paúl

1. Usar `src/*/models.py`, las migraciones y [tools/diagramas/modelo_django.json](../../tools/diagramas/modelo_django.json) como inventario de lo implementado; `db/schema.sql` sigue siendo referencia lógica histórica.
2. Tomar nombres y columnas del E-R nuevo. Cada página repite solo las entidades necesarias para leer ese módulo.
3. Resolver con los responsables las brechas de reglas, seguridad y Curso–TipoUso antes de cerrar scripts o stored procedures. No crear tablas para las clases propuestas de la vista UML 09.
4. Para APA 7, insertar las vistas individuales: **Figura N**, *Diagrama de clases de [módulo]*, imagen, y *Nota. Elaboración del equipo Scrum 3. Se muestran atributos, operaciones, asociaciones y multiplicidades UML; las clases propuestas se identifican expresamente.* El número depende del documento consolidado.

## Validación reproducible

Desde `src`, con entorno virtual y dependencias del proyecto:

```powershell
$env:SIPAD_DB_NAME = ''  # usar exclusivamente SQLite local
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe ..\tools\diagramas\exportar_modelos.py
```

Desde `tools/diagramas`, con Node y npm:

```powershell
npm ci
npm run diagramas
```

`exportar_modelos.py` inspecciona metadatos sin consultar ni modificar la BD. El generador produce elementos nativos editables de draw.io y vistas SVG/PNG a partir de los mismos nodos y relaciones. Las páginas conservan sus nombres para facilitar la revisión. Abrir los `.drawio` en diagrams.net permite editar cajas, compartimentos y conectores.

Resultados de la revisión: nueve pruebas aprobadas, comprobación Django sin incidencias y `makemigrations --check --dry-run` sin cambios. La cobertura actual solo alcanza roles, acceso al inicio, unicidad de facultad, fechas de período, suma de horas y tres casos de solapamiento; el resto debe comprobarse con el plan SIPAD-49.

Se aplicaron las migraciones y se cargaron los datos demo en SQLite local. Con el servidor local se verificó `/login/` → 200, `/` → 302 al login y `/admin/` → 302 al login del administrador. No se creó una cuenta administrativa persistente. La entrega revisada contiene 18 páginas (10 UML y 8 E-R), conserva los campos de las 26 tablas seleccionadas y añade operaciones de negocio, verbos de dominio y una vista general. Las vistas PNG tienen un ancho mínimo de 1600 px. La validación de estructura y las inspecciones visuales no equivalen a una aprobación del PO o Scrum Master.
