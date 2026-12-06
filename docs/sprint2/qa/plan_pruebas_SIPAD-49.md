# Plan de pruebas SIPAD Sprint 2

**SIPAD-49 · Versión 0.2 para revisión · 20 de noviembre de 2026**  
**Responsable de QA:** Alejandro Salgado · **Revisión del plan:** Paúl Morales  
**Ubicación de referencia:** `docs/sprint2/qa/plan_pruebas_SIPAD-49.md` · **Destino del eventual PR:** `develop`

## 1. Objetivo y alcance

El plan define cómo verificar HU01–HU06, registrar la revisión de los entregables del Sprint 2 y preparar la regresión de las decisiones técnicas que pasan a los sprints siguientes. Contiene 28 casos funcionales, 6 revisiones de prototipos, 10 pruebas de base de datos y reglas, 8 escenarios de regresión para el MVP y una matriz de veredicto de las 28 incidencias del Sprint 2.

El cierre documental del Sprint 2 se evalúa con prototipos, decisiones, documentos y revisiones de PR. La aceptación funcional de cada HU se evalúa sobre la versión ejecutable de su unidad de trabajo (UT6). El estado «Finalizada» de una tarea de diseño representa el cierre registrado en Jira. Las pruebas automatizadas de la línea base se reportan en la sección 8.

**Fuentes:** [SIPAD-49](https://sipad-uees.atlassian.net/browse/SIPAD-49), criterios de [HU01–HU06](https://sipad-uees.atlassian.net/issues/?jql=key%20in%20%28SIPAD-23%2CSIPAD-24%2CSIPAD-25%2CSIPAD-26%2CSIPAD-27%2CSIPAD-28%29), [decisión del alcance MVP](https://sipad-uees.atlassian.net/browse/SIPAD-90) y [plan base del PR #5](https://github.com/PaulMoralesG/sipad-uees/pull/5).

## 2. Entorno y datos de prueba

| Elemento | Preparación |
|---|---|
| Versión | Registrar SHA completo del PR, rama base y fecha. Para probar integración, usar el SHA integrado. Mantener evidencia separada por versión. |
| Aplicación | Python y dependencias de `src/requirements.txt`. Ejecutar los comandos dentro de `src`. Usar datos ficticios y una copia aislada. |
| Bases de datos | SQLite para el control rápido. PostgreSQL 16 aislado para migraciones, persistencia, restricciones dependientes del motor y regresión del PR #12. Confirmar el motor y destino efectivo antes de migrar. Las variables del proyecto son `SIPAD_DB_NAME`, `SIPAD_DB_USER`, `SIPAD_DB_PASSWORD`, `SIPAD_DB_HOST` y `SIPAD_DB_PORT`. Los comandos se ejecutan sobre bases de QA desechables. |
| Clientes | Navegador de escritorio y un cliente móvil o emulación. Registrar versiones, resolución y dispositivo. Probar web y móvil cuando la pantalla esté en alcance. |
| Identidades | Administrador, coordinador, director, docente, usuario activo sin permiso, usuario con dos roles autorizados y usuario inactivo. Usar identificadores sintéticos y cuentas separadas para cada caso de bloqueo. |
| Correo | Backend de pruebas con buzón inspeccionable. Usar `example.invalid` y evitar la salida a destinatarios reales. Mantener ocultos los tokens de recuperación en la evidencia compartida. |
| Tiempo | Zona del proyecto `America/Guayaquil`. Controlar el reloj en las pruebas de bloqueo y expiración. Registrar cuándo empieza el bloqueo y verificar el límite de 15 minutos. |
| Catálogos | Institución I01, facultad F01, carreras C01 y C02, campus Norte y Sur, planes P01 y P02, curso A con 2 h de teoría, 1 h práctica y 1 h de laboratorio, curso B sin laboratorio. Preparar un curso apto para dos tipos de aula y otro sin aula compatible. |
| Períodos y jornadas | P2027A del 05/04/2027 al 20/08/2027 y P2027B posterior. En una jornada, franjas 07:00–10:00 y 10:00–13:00. Usar 09:00–11:00 como caso de cruce y 10:00–10:00 como intervalo inválido. |
| Docentes y demanda | Dos docentes vigentes, dos cursos, dos campus y aulas de teoría y laboratorio. Para la regresión del motor, cargar paralelos con solución, choques controlados y una demanda imposible. Usar una identificación sintética única que cumpla el formato que aplique. |

**Controles de ejecución.** Crear un juego nuevo de datos por caso o restablecerlo mediante una transacción o un entorno desechable. Para migraciones repetidas, guardar la clave y valores de un registro de control y compararlos antes y después. Registrar el número de pruebas descubiertas. Una ejecución con cero pruebas requiere revisar el directorio y la configuración.

```powershell
Set-Location src
python -m pip install -r requirements.txt
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --verbosity 2
```

Para cambios de esquema, ejecutar además `python manage.py showmigrations --plan` y `python manage.py migrate --noinput` sobre la base aislada. El comando `cargar_datos_demo` se usa únicamente en un entorno de QA y previa comprobación del destino.

## 3. Casos funcionales HU01 a HU06

**Prioridad:** P1 para criterios de aceptación, seguridad o integridad. P2 para comprobaciones complementarias. **Estado inicial de esta matriz:** sin ejecución individual registrada en esta versión. Al iniciar cada ronda, los casos cuya función o definición indispensable falte se marcan «Bloqueado». Se conserva el ID y se registra la dependencia concreta.

| ID | Historia y criterio | Prioridad | Datos y pasos | Resultado esperado |
|---|---|---|---|---|
| QA-01 | HU01 CA1 · acceso válido | P1 | Enviar el formulario de acceso con cada cuenta activa y verificar la ruta de destino y las funciones visibles. | Se crea una sesión y se muestra el panel y las funciones autorizadas para el rol. |
| QA-02 | HU01 CA1 · credenciales inválidas | P1 | Probar contraseña incorrecta, identificador desconocido y usuario inactivo. Intentar acceder al panel después de cada caso. | No se crea sesión. Se presenta un mensaje de error que no expone estados internos ni permite acceder al panel. |
| QA-03 | HU01 CA2 · quinto intento | P1 | En una cuenta limpia, provocar cuatro fallos y verificar que aún no se active el bloqueo. En otra cuenta limpia, provocar cinco fallos y probar la contraseña correcta inmediatamente. | Tras cuatro fallos aún se puede autenticar. El quinto activa el bloqueo y el ingreso se rechaza durante su vigencia. |
| QA-04 | HU01 CA2 · expiración | P1 | Con cuentas bloqueadas equivalentes y reloj controlado, intentar ingresar a los 14 min 59 s y a los 15 min. | La cuenta permanece bloqueada antes del límite y la autenticación válida se habilita a los 15 min. |
| QA-05 | HU01 CA3 · recuperación por correo | P1 | Solicitar recuperación para la cuenta de control. Inspeccionar el mensaje, abrir el enlace, cambiar la contraseña e intentar ingresar con ambas claves. | El mensaje corresponde a la cuenta y el enlace permite una operación válida. La clave anterior falla y la nueva permite ingresar. |
| QA-06 | HU01 CA3 · token inválido | P2 | Repetir el enlace consumido y probar un token inválido y uno vencido según la vigencia configurada. | Ninguno cambia la contraseña. La vigencia aplicada queda registrada en la evidencia. |
| QA-07 | HU02 CA1 · ciclo del usuario | P1 | Como administrador, crear, editar y desactivar una cuenta. Recargar la ficha y comprobar un nuevo ingreso con la cuenta desactivada. | Los cambios persisten y el nuevo acceso de la cuenta queda deshabilitado. |
| QA-08 | HU02 CA2 · varios roles | P1 | Asignar dos roles permitidos, guardar, recargar y reenviar la misma selección. | Los dos roles persisten una sola vez. Las capacidades coinciden con la matriz aprobada. |
| QA-09 | HU02 CA3 · bitácora | P1 | Crear, editar, cambiar roles y desactivar un usuario mediante las funciones de HU02. Consultar los registros asociados. | Quedan vinculados autor, fecha, acción, entidad y datos de cambio suficientes para trazar cada operación. |
| QA-10 | HU01 CA1 / HU02 · control por rol | P1 | Ingresar como docente o usuario sin permiso. Usar directamente rutas autorizadas solo para administración y probar lectura y escritura. | El servidor deniega las operaciones y no modifica registros. El acceso permitido se mantiene para el administrador. |
| QA-11 | HU03 CA1 · códigos duplicados | P1 | Registrar facultad F01 y carrera C01. Repetir el código de cada entidad dentro del ámbito de unicidad definido por su modelo y criterio. | La segunda alta se rechaza con mensaje identificable y permanece un solo registro por código en su ámbito. |
| QA-12 | HU03 CA2 · integridad de carrera | P1 | Asociar un plan a C01 e intentar eliminarla desde la interfaz. Consultar después el plan y la carrera. | El sistema comunica la dependencia, impide el borrado y conserva ambos registros. |
| QA-13 | HU03 RF03 · relaciones de catálogo | P2 | Crear facultad, carrera y campus con datos válidos. Editar un nombre y volver a los listados. | Los nombres y vínculos configurados persisten. La verificación de un eventual código de campus depende de confirmación. |
| QA-14 | HU04 CA1 · horas semanales | P1 | Crear curso A con valores 2, 1 y 1. Abrir el detalle y editar a 3, 1 y 1. | Se guardan los tres componentes. El total pasa de 4 h a 5 h y coincide en las vistas. |
| QA-15 | HU04 CA1 · límites de horas | P2 | Registrar curso con un componente en cero. Probar un negativo en cada componente por separado. | Se admite cero para el componente que no se imparte. Cada negativo se rechaza y el último dato válido se preserva. |
| QA-16 | HU04 CA2 · curso en varios planes | P1 | Asociar curso A a P01 y P02, abrir ambos planes y quitar solo el vínculo con P01. | El curso se comparte sin duplicarse. Quitar un vínculo preserva P02 y el curso original. |
| QA-17 | HU04 CA2 · vínculo repetido | P2 | Repetir el vínculo de un curso con el mismo plan, y comprobar el conteo. | Existe una sola asociación. La duplicidad se rechaza o se trata de forma idempotente. |
| QA-18 | HU05 CA1 · fechas del período | P1 | Crear un período válido. Repetir con inicio igual al fin y con inicio posterior al fin. | Solo se guarda el intervalo con inicio anterior al fin. Los demás muestran mensaje y conservan el estado anterior. |
| QA-19 | HU05 CA2 · franjas consecutivas | P1 | En la misma jornada, registrar 07:00–10:00 y 10:00–13:00. Recargar la configuración. | Ambas persisten. El límite compartido no se considera solapamiento. |
| QA-20 | HU05 CA2 · cruces e intervalos inválidos | P1 | En la jornada de QA-19, probar 09:00–11:00, 10:00–10:00 y 11:00–10:00. | Cada caso se rechaza con su motivo y no modifica las franjas existentes. |
| QA-21 | HU06 CA1 · identificación única | P1 | Registrar un docente y repetir su identificación con un nombre y correo distintos. | La segunda alta se rechaza y se conserva un solo registro con la identificación de prueba. |
| QA-22 | HU06 CA2 · campus y cursos | P1 | Asignar dos campus y dos cursos. Recargar, retirar un curso y comprobar las relaciones restantes. Repetir en la pantalla móvil cuando esté disponible. | Los vínculos persisten. La edición de un vínculo no borra los demás. |
| QA-23 | HU06 RF06 · valor hora por período | P2 | Registrar valores diferentes para el mismo docente en P2027A y P2027B. Editar solo P2027A y volver a consultar ambos. | El valor actualizado corresponde al período elegido. El otro período conserva su valor. |
| QA-24 | HU01 RNF01 · sesión cerrada | P2 | Ingresar, cerrar sesión y volver a una ruta protegida usando el mismo navegador. | La sesión queda invalidada y la ruta protegida requiere autenticación. |
| QA-25 | HU03 CA2 · borrado sin dependencia | P2 | Intentar borrar una carrera de control sin planes, con el rol autorizado y confirmación de borrado. | Si el flujo incluye la operación, se elimina la carrera aislada y se preservan los demás catálogos. |
| QA-26 | HU04 / SIPAD-52 · tipos de aula | P1 | Cuando se integre la extensión, elegir Teoría y Laboratorio de cómputo para un curso. Guardar y reabrir. | Ambos tipos quedan como alternativas y el sistema conserva vínculos distintos. Las horas siguen registradas en el curso. |
| QA-27 | HU05 CA2 · independencia de jornadas | P2 | Crear la misma franja en dos jornadas diferentes. Verificar además el alcance por período según la implementación aprobada. | Se aplica la validación dentro de la jornada correspondiente. Una restricción global adicional requiere respaldo en la definición aprobada. |
| QA-28 | HU06 RF06 · valor hora inválido | P2 | Probar un valor no numérico y un negativo una vez confirmada la regla monetaria con el PO. | Se comunica el error de formato. El negativo se procesa conforme a la regla aprobada y se preserva el último valor válido cuando corresponde rechazarlo. |

**Dependencias que condicionan el resultado.** HU03 requiere confirmar la identificación de campus. HU05 requiere comprobar el vínculo Período–Jornada–Franja en el PR de construcción y documentar el ámbito persistido. HU02 requiere la matriz de permisos por rol y el contrato de bitácora. HU06 requiere que el PO confirme límites y obligatoriedad del valor hora. Ejecutar las comprobaciones dependientes cuando esté disponible el artefacto o definición y registrar en Jira cualquier diferencia con el criterio.


## 4. Revisión de prototipos y unidades de trabajo

Para cada fila, contrastar PNG web, PNG móvil y el editable común cuando corresponda. Revisar legibilidad, navegación, consistencia con SIPAD-48, campos, estados, errores y trazabilidad entre criterios y unidades de trabajo. Registrar versión y evidencia por plataforma. La aprobación de PO se registra por separado, con su fuente.

| ID | Criterio | Comprobación | Evidencia histórica y seguimiento |
|---|---|---|---|
| WF-01 | HU01 CA4 | Verificar acceso institucional, error de credenciales, bloqueo y recuperación en ambas vistas. | PR #9, `6cd9de8`. Conformidad retrospectiva de diseño. La captura web adicional quedó como ajuste. |
| WF-02 | HU02 CA4 | Verificar listado, alta, edición, varios roles, confirmación de desactivación y trazabilidad de bitácora. | PR #10, `20fb54c`. Conformidad retrospectiva. Falta evidencia visual móvil de alta, edición, selección de roles y desactivación. |
| WF-03 | HU03 CA3 | Verificar facultad, carrera, campus, duplicidad y bloqueo por plan. | PR #18, `b687e6b`. Aprobación de QA. Quedaron formulario y mensajes móviles y la definición del código de campus. |
| WF-04 | HU04 CA3 | Verificar horas por componente, total semanal y asociación a varios planes. | PR #19, `738fb8a`. Aprobación de QA. Quedó completar la selección de varios planes en móvil. |
| WF-05 | HU05 CA3 | Verificar fechas, jornadas, franjas y mensajes de cruce, con navegación web y móvil. | PR #14, `50919fd`. Aprobación de QA. Quedó completar el formulario móvil de edición de período y franjas. |
| WF-06 | HU06 CA3 | Verificar cédula, campus, varios cursos y valor hora identificado por período. | PR #6, `ccfda31`. Aprobación de QA después de corregir cursos múltiples y valor hora por período. |

Para Acta y Visión, comprobar que sean documentos separados, que sus Word y PDF correspondan a la misma versión, que las figuras y referencias sean legibles y que roles y fechas coincidan con las decisiones del PO. Distinguir la evidencia del Parcial I de la entrega académica final del Sprint 2. Para UML, BPMN y casos de uso, abrir el editable, compararlo con la exportación y verificar actores, relaciones, fuentes y excepciones relevantes. Los seguimientos documentales se detallan en la sección 7.

## 5. Base de datos y reglas de asignación

Vinculado con [SIPAD-50](https://sipad-uees.atlassian.net/browse/SIPAD-50), [SIPAD-51](https://sipad-uees.atlassian.net/browse/SIPAD-51), [SIPAD-55](https://sipad-uees.atlassian.net/browse/SIPAD-55), [SIPAD-91](https://sipad-uees.atlassian.net/browse/SIPAD-91) y [SIPAD-105](https://sipad-uees.atlassian.net/browse/SIPAD-105). Usar PostgreSQL 16 aislado para las pruebas de integración. SQLite permite una verificación rápida de lo que cubre la suite disponible.

| ID | Prioridad | Datos y pasos | Resultado esperado |
|---|---|---|---|
| BD-01 | P1 | Aplicar todas las migraciones Django en una base vacía e inspeccionar tablas, estado de migraciones y reglas iniciales. | Esquema creado desde Django con el conjunto inicial de reglas y sin errores. |
| BD-02 | P1 | Migrar desde la revisión anterior en una copia de QA con datos. Insertar o identificar un registro de control. Ejecutar `migrate` de nuevo y comparar clave, atributos y conteos. | La primera migración incorpora los cambios. La repetición conserva los datos, evita duplicados y no vuelve a aplicar cambios ya registrados. |
| BD-03 | P1 | Consultar la regla inicial de máximo continuo, pausa y duración académica tras migrar. | Los valores iniciales son 4 horas académicas continuas, 15 minutos de pausa y 60 minutos por hora académica. Las unidades quedan explícitas. |
| BD-04 | P1 | Intentar repetir el código de una regla en el mismo período y ámbito, con carrera nula y con carrera asignada. Registrar una configuración de control en un ámbito distinto. | Se impiden duplicados en el mismo ámbito, incluso para la regla con carrera nula. Una configuración válida para un ámbito distinto se conserva. |
| BD-05 | P1 | Cargar una regla global y otra para el período. Cuando el selector esté implementado, consultar ambos períodos y desactivar la específica para probar el retorno a la global. | El período configurado toma su regla específica. Los demás usan la global aplicable. Confirmar la precedencia con carrera en SIPAD-91 antes de adjudicar el caso combinado. |
| BD-06 | P1 | Guardar un valor de regla válido y otro incompatible con su tipo. Consultar el valor persistido y cómo lo consume el selector. | El valor válido se interpreta según su tipo. El valor incompatible se rechaza sin afectar la configuración válida. |
| BD-07 | P1 | Ejecutar `db/ejecutar.bat` en QA con destino PostgreSQL válido, sin variables requeridas y con conexión que falle. | Se reconoce el destino esperado. La falta de configuración no continúa sobre SQLite y el fallo de migración devuelve error. Seguimiento de SIPAD-91. |
| BD-08 | P2 | Comparar modelos y migraciones con el diccionario mediante una lista de tablas, columnas, tipos, obligatoriedad, PK, FK, unicidad y reglas base. | No hay omisiones materiales para los modelos en alcance. Los detalles de redacción y tipos quedan registrados por campo. |
| BD-09 | P1 | Inspeccionar README, scripts y opciones de reinicio. Ejecutar únicamente la ruta estándar sobre una base aislada con un dato de control. | La guía identifica a Django como fuente del esquema, y la ruta estándar conserva datos. Cualquier reinicio queda fuera de esa ruta y se revisa en SIPAD-91. |
| BD-10 | P2 | Si se entrega el CI de reemplazo, modificar un archivo del workflow en un PR de prueba y revisar el resultado sobre PostgreSQL 16. | Se dispara el control cuando cambia su configuración, aplica migraciones, comprueba que el dato de control se conserva y ejecuta las pruebas. La ausencia de pruebas o de validación requerida deja una señal de fallo. |

## 6. Regresión para los siguientes sprints

Estos escenarios trasladan decisiones de Sprint 2 a la ejecución futura y complementan el plan funcional de HU01–HU06. Los casos de construcción se registran inicialmente como pendientes de ejecución.

| ID | Prioridad | Referencia y pasos | Resultado esperado |
|---|---|---|---|
| RG-01 | P1 | HU07/HU08: cargar disponibilidad y catálogos sintéticos. Generar para docentes con franjas compatibles y aulas con tipos y capacidades diferentes. | Solo se asignan franjas disponibles y aulas compatibles con capacidad suficiente. |
| RG-02 | P1 | HU09: importar un lote con filas válidas y una inválida. Contrastar resultados e incidencias contra el archivo original. | Se conservan las filas válidas y la fila incorrecta se reporta con causa verificable. |
| RG-03 | P1 | HU10 / SIPAD-47 y 52: generar un horario con un paralelo sin aula compatible. Consultar estado, porcentaje asignado y detalle. | La propuesta nace en Borrador. El paralelo queda sin aula y con incidencia. El indicador y su denominador se corresponden con la demanda de la prueba. |
| RG-04 | P1 | HU11 / SIPAD-54: provocar choques separados de docente, aula y paralelo. Incluir franjas contiguas, propuesta en curso, Aprobado y Publicado vigentes del mismo período, versiones antiguas, otro período y el bloque que se reemplaza. | Solo se reportan cruces pertinentes según el tipo de recurso y la coincidencia temporal. Se excluyen el bloque reemplazado, otro período y versiones antiguas o rechazadas. |
| RG-05 | P1 | HU16: comparar escenarios con 4 y más de 4 horas académicas continuas, y pausas de 14 y 15 min. Repetir con configuración específica de período. | Se respetan el límite y pausa vigentes, considerando la duración académica parametrizada. El selector aplica la regla del período cuando corresponde. |
| RG-06 | P1 | HU13 / SIPAD-53: recorrer Borrador, revisión, aprobación y publicación con cuentas separadas. Probar saltos, rechazo sin observación y aprobación/publicación ante clases pendientes o conflictos. | Coordinación envía y publica, Dirección aprueba o rechaza con observación. Se bloquean saltos, acciones de roles no autorizados y publicación o aprobación cuando la propuesta no cumple las condiciones. Queda trazabilidad de rechazos y cambios de versión. |
| RG-07 | P1 | HU13/HU14: publicar V1, abrir una corrección V2 y consultar por docente, aula y paralelo. Repetir después de publicar V2. | V1 sigue visible como vigente hasta su reemplazo. Después aparece V2 como publicada vigente. Una corrección no edita directamente V1. |
| RG-08 | P2 | HU12: mover un bloque en Borrador, probar un movimiento que provoque cruce y deshacer el último cambio. Intentar editar directamente un horario Aprobado o Publicado. | Se guarda el movimiento válido, se informa el conflicto y se puede deshacer el último cambio. Los horarios aprobados o publicados conservan su integridad. |

**Alcance del MVP confirmado.** Se incluyen HU01 a HU14 y HU16. HU12 se incorporó al Sprint 4 por decisión del PO del 20/11, registrada en la Tabla 58 del Documento Visión. HU15 y HU17 a HU20 quedan como historias secundarias. La bitácora de cambios sigue siendo un criterio propio de HU02. [Constancia de alcance](https://sipad-uees.atlassian.net/browse/SIPAD-90?focusedCommentId=10231).

## 7. Veredicto de las 28 incidencias del Sprint 2

Los veredictos indican el alcance de la evidencia disponible al 20/11/2026. **QA aprobado** corresponde a una aprobación registrada. **Conforme retrospectivo** indica que QA revisó después de integrar. **Conforme documental** indica que QA revisó la evidencia citada y registró la constancia en Jira. **Cierre registrado** identifica tareas finalizadas sin evidencia suficiente para una conformidad independiente. El commit es el revisado o la referencia local indicada. «No aplica» identifica una decisión en Jira. «No corroborado» se usa cuando no se verificó el SHA.

| Tarea | Qué se revisó o qué acredita el cierre | PR o documento | Commit | Veredicto y seguimiento |
|---|---|---|---|---|
| [SIPAD-23](https://sipad-uees.atlassian.net/browse/SIPAD-23) | HU01, prototipos web y móvil con acceso, errores, bloqueo y recuperación. | PR #9, WF-01 | `6cd9de8` | Conforme retrospectivo con ajuste menor de PNG. Bloqueo, recuperación y panel por rol requieren validación funcional. |
| [SIPAD-24](https://sipad-uees.atlassian.net/browse/SIPAD-24) | HU02, altas, roles y desactivación representados en diseño. | PR #10, WF-02 | `20fb54c` | Conforme retrospectivo con observaciones. Completar el flujo móvil y probar bitácora, roles y permisos. |
| [SIPAD-25](https://sipad-uees.atlassian.net/browse/SIPAD-25) | HU03, estructura institucional, código duplicado y borrado protegido. | PR #18, WF-03 | `b687e6b` | QA aprobado para prototipo. Seguimiento de formulario y mensajes móvil e identificación de campus. |
| [SIPAD-26](https://sipad-uees.atlassian.net/browse/SIPAD-26) | HU04, tres tipos de horas y asociación a planes. | PR #19, WF-04 | `738fb8a` | QA aprobado para prototipo. Falta selección de varios planes en el formulario móvil. |
| [SIPAD-27](https://sipad-uees.atlassian.net/browse/SIPAD-27) | HU05, períodos, jornadas, fechas y cruce de franjas. | PR #14, WF-05 | `50919fd` | QA aprobado para prototipo. Completar formulario móvil de edición y probar validaciones. |
| [SIPAD-28](https://sipad-uees.atlassian.net/browse/SIPAD-28) | HU06, cursos múltiples y valor hora por período en web y móvil. | PR #6, WF-06 | `ccfda31` | QA aprobado para prototipo tras correcciones. Pendiente ejecución funcional. |
| [SIPAD-44](https://sipad-uees.atlassian.net/browse/SIPAD-44) | Archivo CODEOWNERS de la entrega inicial y revisión de configuración del repositorio. | PR #17, `.github/CODEOWNERS` | `03afb79` | QA aprobado para el archivo. Confirmación operativa de asignación y protección de rama como seguimiento. |
| [SIPAD-45](https://sipad-uees.atlassian.net/browse/SIPAD-45) | Acta de Constitución en Word y PDF, documento independiente. | PR #26 y corrección PR #28 | `7b06b48` · `ebf422b` | QA aprobado con observaciones documentales. Aplicar la definición de roles posterior de SIPAD-86. |
| [SIPAD-46](https://sipad-uees.atlassian.net/browse/SIPAD-46) | Revisión de modelos, UML y entidad-relación en editable y exportaciones. | PR #4, diagramas y revisión de modelos | `e582857` | Entrega integrada y tarea cerrada. Evidencia de entrega y 9 pruebas registradas por el autor. |
| [SIPAD-47](https://sipad-uees.atlassian.net/browse/SIPAD-47) | Comparación del enfoque voraz con la programación por restricciones y justificación de la segunda opción. | Propuesta de Wilson y cierre de Paúl, 18/11 | No aplica | Conforme documental. Probar demanda sin solución en HU10/HU11. [Constancia QA](https://sipad-uees.atlassian.net/browse/SIPAD-47?focusedCommentId=10225). |
| [SIPAD-48](https://sipad-uees.atlassian.net/browse/SIPAD-48) | Guía de estilo, plantillas y calendario web/móvil. | PR #13 | `77456f1` | QA aprobado para diseño. Seguimiento de filtros por rol y distinción entre consulta publicada y planificación. |
| [SIPAD-49](https://sipad-uees.atlassian.net/browse/SIPAD-49) | Plan de 52 casos y comprobaciones, matriz de 28 incidencias y protocolo de revisión. | PR #5 y [PR #48](https://github.com/PaulMoralesG/sipad-uees/pull/48) | `788636a` (plan inicial) · `a8868c0` (integración) | Plan v0.2 aprobado por Paúl e integrado el 20/11. SIPAD-49 finalizada; la ejecución funcional sigue en las UT6. |
| [SIPAD-50](https://sipad-uees.atlassian.net/browse/SIPAD-50) | Modelos y migraciones como fuente única del esquema y retiro de SQL paralelo. | PR #12 | `406c3b4` · integración `dd8b14f` | QA aprobado el 18/11. Integración registrada en Jira el 19/11. Observaciones no bloqueantes en SIPAD-91. |
| [SIPAD-51](https://sipad-uees.atlassian.net/browse/SIPAD-51) | Modelo y migraciones de reglas, con configuraciones iniciales 4 h, 15 min y 60 min. | PR #12. El PR #15 quedó cerrado y su alcance pasó al #12. | `406c3b4` · integración `dd8b14f` | QA aprobado para persistencia y datos iniciales. Precedencia y consumo del selector se verifican en el Sprint 3. |
| [SIPAD-52](https://sipad-uees.atlassian.net/browse/SIPAD-52) | Tipos de aula como alternativas por curso, sin horas por tipo y con incidencia si no hay aula compatible. | Decisión del PO, 18/11 | No aplica a la decisión | Conforme documental. Verificar implementación en HU04/HU08 y motor. [Constancia QA](https://sipad-uees.atlassian.net/browse/SIPAD-52?focusedCommentId=10226). |
| [SIPAD-53](https://sipad-uees.atlassian.net/browse/SIPAD-53) | Flujo de estados y acciones por rol aceptados por el PO. | Decisiones del PO, comentarios 18 y 19/11 | No aplica a la decisión | Aprobación funcional del diseño por el PO. Queda validación técnica del motor y control efectivo de versiones. |
| [SIPAD-54](https://sipad-uees.atlassian.net/browse/SIPAD-54) | Comparar la propuesta con horarios vigentes Aprobados y Publicados del mismo período, excluyendo el bloque reemplazado. | Decisión en Jira y aclaración en SIPAD-53 | No aplica a la decisión | Conforme documental. Ejecutar con versiones y períodos de control en HU11. [Constancia QA](https://sipad-uees.atlassian.net/browse/SIPAD-54?focusedCommentId=10227). |
| [SIPAD-55](https://sipad-uees.atlassian.net/browse/SIPAD-55) | Diccionario de datos. La constancia de QA reporta 22 modelos y 117 campos contrastados con Django. | PR #40, `docs/sprint2/diccionario_datos.md` | `b28829f` · integración `ed385ac` | QA aprobado el 18/11 e integración registrada en Jira el 19/11. Seis observaciones menores como seguimiento. |
| [SIPAD-56](https://sipad-uees.atlassian.net/browse/SIPAD-56) | Documento Visión y Acta separados en Word y PDF, con portada del 21/11. Entrega final documentada en Blackboard. | [PR #49](https://github.com/PaulMoralesG/sipad-uees/pull/49), [PR #50](https://github.com/PaulMoralesG/sipad-uees/pull/50) y [PR #51](https://github.com/PaulMoralesG/sipad-uees/pull/51) | `d722f2b` · `cbbb315` · `0ac374a` | Conforme documental. Paúl registró la entrega final como Enviado el 21/11. La entrega del Parcial I consta por separado. [Constancia QA](https://sipad-uees.atlassian.net/browse/SIPAD-56?focusedCommentId=10228). |
| [SIPAD-57](https://sipad-uees.atlassian.net/browse/SIPAD-57) | UML de casos de uso, 20 tablas y trazabilidad con RF01–RF20. | PR #21 | `b217b81` | QA aprobado para documentación. Alinear CU06, CU11, CU13 y CU16 con decisiones finales y revisar exportación PNG. |
| [SIPAD-58](https://sipad-uees.atlassian.net/browse/SIPAD-58) | BPMN de planificación, editable y exportación. | PR #22 | `3c3cfd0` | QA aprobado para el diagrama. Seguimiento de carga parcial, paralelos sin asignar, versiones y legibilidad. |
| [SIPAD-59](https://sipad-uees.atlassian.net/browse/SIPAD-59) | Visión con usuarios y permisos (2.2), módulos (2.4), criterios de validación de RNF (Tabla 6) y Scrum adaptado (7.1). | Documento Visión y constancia de Paúl del 07/11 | `2b4179a` | Conforme documental. La medición de RNF continúa en SIPAD-107. [Constancia QA](https://sipad-uees.atlassian.net/browse/SIPAD-59?focusedCommentId=10229). |
| [SIPAD-86](https://sipad-uees.atlassian.net/browse/SIPAD-86) | Aprobación del Acta por el PO. Dirección aprueba y Coordinación publica. Cierre del Sprint 4 el 12/12 y entrega del MVP el 13/12. | Decisión del PO del 18/11 y Acta final ([PR #51](https://github.com/PaulMoralesG/sipad-uees/pull/51)) | `0ac374a` | Conforme documental. Formalización de firmas según lo acordado por el PO. [Constancia QA](https://sipad-uees.atlassian.net/browse/SIPAD-86?focusedCommentId=10230). |
| [SIPAD-90](https://sipad-uees.atlassian.net/browse/SIPAD-90) | Alcance del MVP y confirmación de incorporación de HU12 en el Sprint 4. | Decisión inicial del PO y Documento Visión final, Tabla 58 ([PR #50](https://github.com/PaulMoralesG/sipad-uees/pull/50)) | `cbbb315` | Conforme documental. HU01 a HU14 y HU16 dentro del MVP. HU15 y HU17 a HU20 quedan como secundarias. [Constancia QA](https://sipad-uees.atlassian.net/browse/SIPAD-90?focusedCommentId=10231). |
| [SIPAD-132](https://sipad-uees.atlassian.net/browse/SIPAD-132) | Ajustes de Acta y Visión por decisiones del PO sobre roles, fechas y alcance del MVP. | Acta y Visión, [PR #44](https://github.com/PaulMoralesG/sipad-uees/pull/44) | `3e88402` | Integración confirmada. Los roles y las fechas coinciden en las versiones finales de ambos documentos. La entrega académica consta en SIPAD-56. |
| [SIPAD-133](https://sipad-uees.atlassian.net/browse/SIPAD-133) | Reorganización de Acta y Visión y actualización de la ruta al editable. | [PR #45](https://github.com/PaulMoralesG/sipad-uees/pull/45) y README del Parcial I | `d45aae1` | Integración confirmada. Los cuatro archivos están en sus carpetas y la ruta al editable existe. |
| [SIPAD-136](https://sipad-uees.atlassian.net/browse/SIPAD-136) | Minuta de cierre del Sprint 2 y arranque del Sprint 3. | [PR #46](https://github.com/PaulMoralesG/sipad-uees/pull/46) y minuta del 19/11 | `eab6a46` | Integración confirmada. La minuta refleja el estado del 19/11, antes del cierre de SIPAD-49 y de la entrega final. |
| [SIPAD-137](https://sipad-uees.atlassian.net/browse/SIPAD-137) | Responsabilidad de minutas, Acta, Visión y riesgos en CODEOWNERS. | [PR #47](https://github.com/PaulMoralesG/sipad-uees/pull/47) y `.github/CODEOWNERS` | `f977b73` | Integración confirmada. Las rutas de gestión corresponden a Paúl y se conserva la regla general de QA. Verificación limitada a la configuración versionada. |

### Estado final de los PR de base de datos y diccionario

- **PR #12:** aprobado por QA el 18/11 sobre `406c3b4`, con integración en `develop` el 19/11 según SIPAD-50 y SIPAD-51. SIPAD-91 conserva las observaciones de `ejecutar.bat`, documentación y precedencia de reglas. [PR #12](https://github.com/PaulMoralesG/sipad-uees/pull/12)
- **PR #40:** aprobado por QA el 18/11 sobre `b28829f`, con integración el 19/11 según SIPAD-55. Quedan seis ajustes menores para las siguientes revisiones del diccionario. [PR #40](https://github.com/PaulMoralesG/sipad-uees/pull/40)
- **PR #39:** el flujo original para scripts SQL quedó cerrado sin integrar, según Paúl. El eventual reemplazo de CI con Django y PostgreSQL 16 se revisa con BD-10 cuando exista evidencia de entrega. [SIPAD-49](https://sipad-uees.atlassian.net/browse/SIPAD-49)


## 8. Resultados de ejecución disponibles

| Referencia | Entorno | Resultado observado | Cobertura y límite |
|---|---|---|---|
| Plan original, línea base histórica `2b4179a` | SQLite, según el plan del PR #5 | 9 pruebas aprobadas. | Evidencia previa del equipo. |
| Copia local de `origin/develop` en `11a6be97a050b76408c6653fae8f713316d2ea08`, ejecución del 20/11 | Python 3.12.10, Django 5.2.19, SQLite de pruebas en memoria | 9 de 9. `check` sin incidencias y `makemigrations --check --dry-run` sin cambios. | Tres pruebas de seguridad básica, tres de integridad o cálculo académico y tres de la utilidad de solapamiento. La referencia local antecede a la integración del PR #12 registrada en Jira. |
| Commit revisado del PR #12, `406c3b4`, ejecución del 20/11 | Python 3.12.10, Django 5.2.19, SQLite de pruebas en memoria | 14 de 14. `check` sin incidencias y `makemigrations --check --dry-run` sin cambios. Aplicaron las migraciones de reglas y carga inicial. | Incluye las 9 pruebas base y 5 de datos iniciales, unicidad global y por carrera, conversión de tipos y rechazo de valor inválido. Pendiente repetir sobre PostgreSQL 16 y comprobar el commit de integración. |
| Revisión independiente de Paúl sobre `develop`, `f977b73`, el 20/11 | SQLite y PostgreSQL 16.15 aislado | 14 de 14 pruebas en cada motor. Migraciones limpias y dato de control conservado al repetir `migrate`. | Evidencia de BD-01 a BD-03, incluidas reglas base de 4 horas, 15 minutos y 60 minutos. [Evidencia de cierre](evidencia_pruebas_cierre_sprint2.md). |

**Restricciones de esta evidencia.** La suite base cubre grupos, protección del inicio y autenticación mediante cliente de pruebas. También cubre duplicidad de facultad, fechas invertidas, suma de horas y cruces simples. El login real, correo, bloqueo de cuenta, bitácora, interfaces HU02–HU06 y motor completo requieren casos específicos. Cada ejecución del 20/11 conserva el SHA y entorno que le corresponden.

## 9. Protocolo de revisión, defectos y cierre

1. **Preparar la revisión.** Identificar tarea, PR, SHA exacto, rama base y dependencias. Confirmar criterios en Jira, adjuntar los artefactos y seleccionar los casos pertinentes.
2. **Evaluar el cambio.** Inspeccionar el diff y ejecutar la suite del PR cuando corresponda. Si hay migraciones o restricciones, añadir pruebas contra PostgreSQL 16 aislado. Para entregas documentales, comparar el editable y su exportación y registrar qué secciones y decisiones se revisaron.
3. **Registrar resultados.** Usar «Aprobado», «Fallido», «Bloqueado» o «No ejecutado». «Aprobado» exige resultado observado y evidencia. «Fallido» exige un defecto reproducible. «Bloqueado» identifica la dependencia con dueño y condición de desbloqueo. «No ejecutado» indica que el caso sigue en cola. Repetir las comprobaciones afectadas cuando cambie el commit.
4. **Gestionar defectos.** Registrar en Jira historia, caso, SHA, entorno, datos, pasos reproducibles, esperado, observado, impacto y evidencia. Tratar como bloqueantes la pérdida de datos, el acceso indebido, los fallos de migración y las desviaciones P1 que impidan satisfacer un criterio. Registrar observaciones menores con incidencia de seguimiento, dueño y criterio para verificar la corrección.
5. **Emitir veredicto de QA.** Guardar resumen y evidencia en el PR y en la incidencia. Alejandro revisa los PR de sus compañeros que requieren QA. Paúl revisa de forma independiente las entregas de Alejandro y coordina la integración a `develop` según el flujo del equipo. El PO valida decisiones funcionales y documentos bajo su responsabilidad.
6. **Cerrar la ejecución funcional.** Confirmar criterios obligatorios, regresión afectada, evidencia por plataforma y ausencia de defectos bloqueantes. Consolidar totales de casos diseñados, ejecutados, aprobados, fallidos, bloqueados y no ejecutados. El porcentaje de aprobación usa los casos ejecutados como denominador y se informa junto con la cobertura de ejecución.

| Control | Evidencia mínima |
|---|---|
| Identificación | Historia y criterio, ID del caso, PR y SHA completos, fecha, revisor y entorno. |
| Ejecución | Datos o referencia del conjunto de prueba, pasos, resultado esperado y observado, estado y duración cuando aplique. |
| Suite automática | Comando, motor y versión de base, pruebas descubiertas, aprobadas y fallidas, y referencia al log. |
| Defecto o bloqueo | Jira vinculado, impacto, condición de desbloqueo y responsable. |
| Decisión | Alcance de la conformidad, observaciones y siguiente responsable. |

```text
Caso / criterio / tarea:
PR / SHA / rama base:
Fecha / revisor / navegador / motor:
Datos y preparación:
Pasos ejecutados:
Resultado esperado:
Resultado observado:
Estado:
Evidencia:
Defecto o dependencia:
Decisión QA y siguiente responsable:
```

## 10. Cierre documental y ejecución pendiente

Paúl aprobó la versión 0.2 e integró el [PR #48](https://github.com/PaulMoralesG/sipad-uees/pull/48) el 20/11. La sección 7 enlaza las siete constancias de QA, identifica los cuatro commits de integración verificados y conserva el estado final de los PR #12 y #40. La sección 8 incorpora la evidencia de PostgreSQL 16. SIPAD-91 reúne los ajustes de ejecución y precedencia de reglas. Las pruebas funcionales siguen en las tareas correspondientes.

| Bloque de ejecución posterior | Tareas de referencia |
|---|---|
| HU01 a HU06 | SIPAD-65, 69, 73, 77, 81 y 85 |
| Datos, catálogos, disponibilidad, demanda, reglas y motor | SIPAD-92, 103, 104, 105 y 106 |
| Requisitos no funcionales y pruebas integrales | SIPAD-107 y 110 |
| Ajuste manual, aprobación y publicación, consulta | SIPAD-125, 128 y 131. |
