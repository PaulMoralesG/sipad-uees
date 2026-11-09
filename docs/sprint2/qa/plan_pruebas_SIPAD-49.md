# SIPAD-49 · Plan de pruebas HU01–HU06

**Responsable QA:** Alejandro Salgado · **Preparado:** 09/11/2026 · **Entrega prevista:** 21/11/2026.

## Alcance y referencias

Plan derivado de los criterios de aceptación vigentes en Jira, consultados el 09/11/2026: [HU01 / SIPAD-23](https://sipad-uees.atlassian.net/browse/SIPAD-23), [HU02 / SIPAD-24](https://sipad-uees.atlassian.net/browse/SIPAD-24), [HU03 / SIPAD-25](https://sipad-uees.atlassian.net/browse/SIPAD-25), [HU04 / SIPAD-26](https://sipad-uees.atlassian.net/browse/SIPAD-26), [HU05 / SIPAD-27](https://sipad-uees.atlassian.net/browse/SIPAD-27) y [HU06 / SIPAD-28](https://sipad-uees.atlassian.net/browse/SIPAD-28). La tarea de QA es [SIPAD-49](https://sipad-uees.atlassian.net/browse/SIPAD-49).

Hay dos momentos de revisión: los wireframes y unidades de trabajo para el examen del 14/11, con revisión PO/QA el 13/11; y las pruebas funcionales cuando se implemente cada historia. Un wireframe aprobado no demuestra que la función esté programada. La guía vigente de referencia es `docs/guia_uml.md` y la plantilla compartida corresponde a SIPAD-48.

## Preparación y datos

- Usar SQLite local o una base de pruebas aislada. Nunca ejecutar pruebas destructivas sobre la BD compartida del equipo.
- Instalar `src/requirements.txt` en `src/.venv`; aplicar migraciones y ejecutar `cargar_datos_demo` solo en la base local. La suite Django crea y destruye su propia base de pruebas.
- Preparar usuarios de prueba: administrador, coordinador, docente, usuario con dos roles, usuario activo e inactivo. No usar credenciales personales. La migración crea grupos, pero los permisos funcionales deben ser configurados por HU02; `is_staff` no equivale a pertenecer al grupo Administrador.
- Datos académicos: institución y facultad, dos carreras, dos planes, dos campus y dos cursos. Curso de control: teoría 2 h, práctica 1 h, laboratorio 1 h, total 4 h. Período válido: 05/04/2027–20/08/2027. Jornadas 07:00–13:00 y 13:00–18:00; jornada solapada 12:00–14:00.
- Docente ficticio de control: cédula `0900000001`, correo `qa.docente@example.invalid`, dos campus y dos cursos habilitados. Verificar primero que no exista ese registro en la base aislada. Limpiar los datos propios al terminar o descartar la base.
- Para recuperación de contraseña, usar un backend de correo local/de pruebas que permita inspeccionar el mensaje y el enlace. No enviar correos reales desde QA.

## Matriz funcional

**Estado inicial de todos los casos de esta matriz: no ejecutado.** Las pruebas automatizadas existentes se detallan por separado; no se atribuye su resultado a casos que no cubren. P1 = requisito que bloquea la aceptación funcional; P2 = comprobación complementaria.

| ID | Criterio / prioridad | Precondición y pasos | Resultado esperado |
|---|---|---|---|
| QA-01 | HU01 CA1 · P1 | Usuario activo con rol configurado. Enviar el formulario real de login con credenciales válidas. | Se crea la sesión y se muestra el panel autorizado para ese rol. |
| QA-02 | HU01 CA1 · P1 | Repetir QA-01 con contraseña incorrecta y con usuario inactivo. | No se inicia sesión; se muestra error sin exponer datos sensibles. |
| QA-03 | HU01 CA2 · P1 | Usuario activo sin bloqueos. Realizar cuatro intentos erróneos y luego el quinto. Intentar credenciales válidas durante el bloqueo. | El quinto fallo bloquea la cuenta durante 15 min; durante ese tiempo tampoco acepta la contraseña válida. |
| QA-04 | HU01 CA2 · P1 | Cuenta bloqueada en QA-03. Con reloj de prueba, comprobar a los 14 min 59 s y a los 15 min desde el bloqueo. | Continúa bloqueada antes del límite y permite autenticación válida al cumplirse los 15 min. No requiere esperar 15 min reales en una prueba automatizada. |
| QA-05 | HU01 CA3 · P1 | Solicitar recuperación para una cuenta de prueba con correo. Abrir el enlace recibido, cambiar la clave y volver a ingresar. | Se genera el mensaje de recuperación; la clave anterior deja de funcionar y la nueva permite iniciar sesión. |
| QA-06 | HU01 CA3 · P2 | Reutilizar el enlace ya consumido y probar uno inválido o vencido. | No permite cambiar otra vez la contraseña con ese enlace. La duración debe estar documentada por HU01. |
| QA-07 | HU02 CA1 · P1 | Administrador autorizado crea un usuario, lo edita y lo desactiva. Verificar los cambios y probar el login de la cuenta desactivada. | Cambios persistentes y cuenta inactiva sin acceso. |
| QA-08 | HU02 CA2 · P1 | Administrador asigna dos roles a un usuario y consulta nuevamente su ficha. | Ambos roles persisten; no se duplica la asociación. |
| QA-09 | HU02 CA3 · P1 | Crear, editar y desactivar un usuario mediante el flujo de HU02. Consultar la bitácora de negocio. | Cada operación registra autor, fecha, entidad, acción y detalle suficiente; el log interno del admin no sustituye por sí solo la bitácora del requisito. |
| QA-10 | HU01 CA1 / HU02 propósito · P1 | Usuario docente o sin permiso solicita directamente la URL de gestión de usuarios. | La operación se rechaza aunque se evite el menú; el panel no concede funciones ajenas al rol. |
| QA-11 | HU03 CA1 · P1 | Registrar una facultad y carrera; intentar registrar otra con el mismo código respectivamente. | Se rechazan ambos duplicados, se informa el campo y no queda un segundo registro. |
| QA-12 | HU03 CA2 · P1 | Carrera asociada a un plan. Intentar eliminarla mediante su pantalla. | Se bloquea el borrado y se explica la dependencia; carrera y plan siguen existiendo. |
| QA-13 | HU03 / RF03 · P2 | Crear facultad, carrera y campus con relaciones válidas, volver al listado y editar un nombre. | Los datos y relaciones persisten y se visualizan correctamente. |
| QA-14 | HU04 CA1 · P1 | Crear curso con teoría 2, práctica 1 y laboratorio 1. Consultar el detalle y sus horas semanales. | Conserva los tres componentes y calcula 4 h semanales. |
| QA-15 | HU04 CA1 · P2 | Probar horas 0 y valores negativos en cada componente. | Acepta cero donde procede y rechaza negativos sin guardar datos inválidos. |
| QA-16 | HU04 CA2 · P1 | Asociar un mismo curso a dos planes y consultar ambos. | Existe un único curso compartido y aparece en los dos planes. |
| QA-17 | HU04 CA2 / integridad · P2 | Repetir la asociación del mismo curso al mismo plan. | Se rechaza la pareja repetida y se conserva una sola asociación. |
| QA-18 | HU05 CA1 · P1 | Crear período con inicio < fin. Repetir con inicio = fin y con inicio > fin. | Solo se guarda el caso válido; los otros muestran error de fechas. |
| QA-19 | HU05 CA2 · P1 | Registrar jornadas contiguas 07:00–13:00 y 13:00–18:00, en el ámbito que defina HU05. | Acepta la contigüidad sin reportar cruce; el límite compartido no solapa. |
| QA-20 | HU05 CA2 · P1 | En el mismo ámbito, intentar añadir 12:00–14:00 cuando existe 07:00–13:00. Probar también inicio >= fin. | Rechaza el solapamiento y los intervalos inválidos; identifica la franja afectada. |
| QA-21 | HU06 CA1 · P1 | Crear docente y repetir su cédula en un segundo registro. | Rechaza el duplicado y conserva un solo docente con esa cédula. |
| QA-22 | HU06 CA2 · P1 | Asociar dos campus y dos cursos habilitados al mismo docente; volver a abrir su ficha. | Todas las asociaciones persisten; ninguna sustituye involuntariamente a la anterior. |
| QA-23 | HU06 / propósito · P2 | Registrar valor hora para docente y período; consultar, editar y volver a consultar. | El valor corresponde al período y docente elegidos. La política de negativos debe quedar acordada antes de aceptar ese campo. |

## Matriz de revisión de wireframes y unidades de trabajo

Los seis casos siguientes tienen estado **pendiente de entrega y revisión del artefacto**. Cada uno requiere dos versiones (web y móvil), PNG y editable Balsamiq/draw.io, navegación clara, campos, botones, errores y unidades de trabajo trazables a los criterios. Las pantallas deben aplicar la guía y plantilla de SIPAD-48. Registrar la versión y aprobación del PO; QA no aprueba en nombre del PO.

| ID | Historia / criterio | Comprobaciones específicas |
|---|---|---|
| WF-01 | HU01 CA4 | Credenciales, error de login, aviso de bloqueo y acceso al flujo de recuperación. |
| WF-02 | HU02 CA4 | Listado, alta, edición, desactivación, asignación de varios roles y acceso a evidencia de auditoría según alcance de la historia. |
| WF-03 | HU03 CA3 | Facultad, carrera y campus; error de código duplicado y bloqueo de borrado por planes asociados. La regla de código de campus requiere aclaración. |
| WF-04 | HU04 CA3 | Planes y cursos, tres tipos de horas, total semanal y asociación de un curso a varios planes. |
| WF-05 | HU05 CA3 | Inicio/fin del período, jornadas y franjas, errores de fechas y de solapamiento. |
| WF-06 | HU06 CA3 | Datos del docente, cédula duplicada, varios campus y cursos habilitados; valor hora identificado por período si se incluye en esta entrega. |

## Decisiones pendientes antes de aceptar las historias

1. **HU03:** Campus no tiene atributo `codigo`, aunque el criterio dice «no se permiten códigos duplicados». Confirmar con el PO si el criterio se limita a facultades y carreras o si requiere ampliar el modelo. No inventar un criterio al ejecutar QA-11/WF-03.
2. **HU05:** Acordar a qué período/jornada pertenecen las franjas y en qué ámbito se compara el solapamiento. El modelo actual solo contiene inicio/fin de Jornada y no tiene relación Jornada–Período. QA-19/20 queda bloqueado hasta definir y programar esa regla.
3. **HU02:** Definir los permisos por rol y la bitácora de negocio. La existencia de los seis grupos no demuestra autorización ni auditoría automática.
4. **HU01:** El bloqueo temporal y la recuperación no están implementados en la base revisada; esos casos no se pueden dar por aprobados con el login estándar.
5. **HU06:** Acordar validación no negativa del valor hora y su alcance de pantalla. La cédula es única en el modelo, pero no hay prueba automatizada específica todavía.

## Ejecución y revisión de cada PR

1. Registrar número de PR, historia, autor, commit exacto y rama base; revisar solo el diff correspondiente y las dependencias relevantes. Obtener una copia aislada del commit si contiene código.
2. Ejecutar `python manage.py test` **desde la carpeta `src`** con SQLite; para cambios de modelos, añadir `python manage.py makemigrations --check --dry-run` y revisar que la migración correspondiente exista. Verificar que se descubran las pruebas esperadas: lanzarlas desde la raíz puede encontrar cero pruebas y devolver código 0; eso no es una validación aprobada. Fallos de pruebas bloquean la aceptación hasta resolverlos.
3. Seleccionar los casos de la matriz afectados y hacer las comprobaciones manuales o automatizadas necesarias. Registrar pasos, esperado, observado, evidencia y entorno. Los casos sin función implementada son «no ejecutado» o «bloqueado», nunca «aprobado».
4. Para diagramas: contrastar nombres con modelos/diccionario, notación, multiplicidades y legibilidad; abrir el editable y comparar su contenido con la imagen entregada. Para wireframes: comprobar web/móvil y editable, reglas de la plantilla y criterios de la HU.
5. Registrar el resultado en el PR y la historia cuando se publique la evidencia. Alejandro revisa las entregas de sus compañeros; Paúl revisa las de Alejandro y aprueba/integra. No aprobar el trabajo propio.

Plantilla de evidencia para cada ejecución:

```text
PR / historia / commit:
Fecha / revisor / entorno:
Casos ejecutados:
Resultado automatizado:
Resultado manual (esperado / observado):
Defectos y evidencia:
Casos bloqueados o no ejecutados:
Decisión QA y siguiente responsable:
```

## Línea base comprobada

En `develop` (`2b4179a`) se ejecutaron las **9 pruebas existentes** con Python 3.12.10 y Django 5.2.19 sobre SQLite: todas pasan; el chequeo Django no informa incidencias y no se detectan cambios de modelos sin migración. No se añadieron pruebas que simulen pantallas todavía inexistentes.

| Archivo | Cobertura real | Límite |
|---|---|---|
| `seguridad/tests.py` · 3 pruebas | Creación de seis grupos, redirección al login y renderizado del inicio tras autenticación mediante `client.login`. | No envía el formulario real; no valida permisos por rol, bloqueo, recuperación o bitácora. |
| `academico/tests.py` · 3 pruebas | Código de facultad único, período con fechas invertidas rechazado por `full_clean`, suma de horas del curso. | No cubre carrera protegida, fechas iguales, relaciones M:N, cédula única o valor hora. |
| `horarios/tests.py` · 3 pruebas | Solapamiento del mismo día, intervalos contiguos y días diferentes. | Solo valida la utilidad `se_solapan`; no valida jornadas persistidas ni motor de conflictos. |

Al consultar los PR abiertos el 09/11 antes de publicar las entregas de Alejandro, no había PR de compañeros pendientes. Esta línea base no constituye revisión de entregas futuras ni aprobación de las seis HU. La revisión PO/QA del 13/11 depende de recibir sus artefactos.
