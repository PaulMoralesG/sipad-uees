# Matriz de calidad del producto SIPAD

**Sprint 3 · SIPAD-107 · Corte de evidencia: 22/11/2026 · Responsable: Alejandro Salgado (QA)**

La matriz relaciona RNF01–RNF09 con criterios medibles, controles y evidencia de ejecución. Sirve como base para la sección de gestión de la calidad del Acta y del Documento Visión en [SIPAD-121](https://sipad-uees.atlassian.net/browse/SIPAD-121) y para el cierre académico de [SIPAD-88](https://sipad-uees.atlassian.net/browse/SIPAD-88).

## 1. Planificar la calidad

Los umbrales se toman de los requisitos y de la Tabla 6 del [Documento Visión del Sprint 2](../../sprint2/documento_vision/Sprint2_Documento_Vision_SIPAD.pdf). El [Acta de Constitución](../../sprint2/acta_constitucion/Acta_Constitucion_SIPAD.pdf) resume las expectativas de seguridad, usabilidad, desempeño, disponibilidad y protección de datos. Se conservan las categorías de [ISO/IEC 25010:2011](https://www.iso.org/standard/35733.html) usadas por la Visión para mantener la trazabilidad del proyecto. [ISO/IEC 25010:2023](https://www.iso.org/standard/78176.html) es la edición vigente del modelo de calidad del producto. Los umbrales de aceptación son los definidos para SIPAD.

| RNF | Característica de la Visión | Criterio y métrica de aceptación | Prioridad |
|---|---|---|---|
| RNF01 | Seguridad | 0 contraseñas en texto plano. Hash con sal de Django (PBKDF2 o superior), redirección HTTP a HTTPS con TLS ≥ 1.2 en producción y acceso limitado al rol autorizado. | Alta |
| RNF02 | Eficiencia de desempeño | Consultas de horario con p95 < 3 s bajo 200 usuarios concurrentes. Generación de un período ≤ 10 min con el conjunto acordado. | Alta |
| RNF03 | Fiabilidad · disponibilidad | Disponibilidad mensual ≥ 99 % en planificación. Solo se excluye el mantenimiento comunicado con al menos 24 h de anticipación. | Media |
| RNF04 | Usabilidad | Interfaz web adaptable y en español. Al menos 4 de 5 usuarios nuevos registran su disponibilidad correctamente en < 5 min sin ayuda. | Media |
| RNF05 | Compatibilidad | 0 defectos críticos en consultas con las dos últimas versiones estables de Chrome, Edge y Firefox y en vistas móviles desde 360 px. | Media |
| RNF06 | Fiabilidad · recuperabilidad | Respaldo diario cifrado con retención de 30 días. RPO ≤ 24 h y RTO < 4 h, comprobados con una restauración de prueba por período académico. | Alta |
| RNF07 | Mantenibilidad | Cobertura ≥ 60 % en lógica de negocio. Arquitectura modular Django y todos los cambios integrados mediante PR revisado. | Media |
| RNF08 | Compatibilidad · interoperabilidad, y portabilidad | API REST versionada y documentada para el sistema académico. Incorporar un campus por configuración o datos, sin cambios de código. | Baja |
| RNF09 | Seguridad · confidencialidad y trazabilidad | Acceso a datos sensibles solo para roles autorizados. 0 datos sensibles en texto claro en logs y registro de los cambios relevantes en bitácora. Aplicar el marco de protección de datos definido en la Visión. | Alta |

**Calidad y grado.** El grado es el conjunto de funciones comprometidas: HU01 a HU14 y HU16. La calidad es el cumplimiento de los criterios de esas funciones. Las historias secundarias pueden quedar fuera del MVP. Los defectos de las funciones incluidas se registran, corrigen y prueban de nuevo antes de dar por cumplido el criterio. Mientras esté pendiente una medición de producto, se conserva su estado y la dependencia que falta.

## 2. Asegurar la calidad

**Prevención** reduce la probabilidad de introducir un defecto. **Inspección** comprueba el proceso o detecta un defecto antes de la entrega. La clasificación se indica en cada control. El PO valida alcance y criterios. El responsable de la historia prepara el cambio y su evidencia. QA verifica y registra resultados. El Scrum Master integra después de la revisión y consolida la evidencia del sprint. Para cambios propios de QA, la revisión independiente corresponde a Paúl, conforme a [CONTRIBUTING](../../../CONTRIBUTING.md).

| RNF | Control de aseguramiento del proceso | Tipo | Evidencia del proceso y responsable |
|---|---|---|---|
| RNF01 | Definir con el PO la matriz de acceso por rol y contemplar hash, HTTPS y TLS al revisar la configuración. | Prevención | Matriz de roles y lista de revisión de configuración. Responsable de seguridad y QA. |
| RNF02 | Acordar las consultas, el conjunto de datos, el entorno y el perfil de carga antes de comparar resultados. | Prevención | Escenario versionado y criterios aceptados por el PO. Responsables de consultas y motor, QA. |
| RNF03 | Acordar el horario de planificación, los puntos de monitoreo y el registro de mantenimientos y avisos. | Prevención | Procedimiento de monitoreo y plantilla de avisos. Responsable de despliegue y Scrum Master. |
| RNF04 | Revisar el prototipo móvil y web con el PO antes de desarrollar el flujo de disponibilidad. | Prevención | Wireframes con constancia del PO y criterios de la HU07. Responsable de interfaz y PO. |
| RNF05 | Definir la matriz de navegadores y tamaños y revisar que la historia tenga evidencia para cada combinación. | Inspección | Lista de combinaciones y evidencia por PR. Responsable de interfaz y QA. |
| RNF06 | Documentar respaldo, cifrado, retención y restauración antes de usar datos compartidos. | Prevención | Procedimiento de respaldo y recuperación con responsables. Responsable de base y despliegue. |
| RNF07 | Usar rama `feature`, PR hacia `develop` y revisión independiente. Comprobar tests, migraciones y cobertura cuando aplique. | Inspección | Diff, revisión, salida de tests y reporte de cobertura por PR; QA y Scrum Master. |
| RNF08 | Versionar el contrato de la API y revisar que la lógica de campus use configuración o registros. | Prevención | Contrato y decisiones de integración. Responsable de integración y QA. |
| RNF09 | Acordar qué roles acceden a cada dato, qué campos pueden aparecer en logs y qué acciones generan bitácora. | Prevención | Matriz de acceso, inventario de eventos y revisión de datos de prueba. Responsable de seguridad, PO y QA. |

### Definición de Hecho

1. La historia cumple sus criterios de aceptación, fue probada por QA y está documentada. QA registra el alcance de su conformidad y los RNF pendientes que dependan de un despliegue u otra etapa. La verificación pendiente se registra en Jira sin dar por cumplido el RNF.
2. La historia está documentada y vinculada a un PR a `develop` con evidencia por caso. La suite de Django se ejecuta en SQLite. PostgreSQL 16 aislado es obligatorio para validar cambios de persistencia, reglas dependientes de la base y el cierre de integración. Se registra el motor, el SHA, los resultados y los defectos.
3. Toda historia integrada tiene revisión independiente. Se registra la constancia del PO para las decisiones de alcance y aceptación que le correspondan. Los criterios funcionales de la historia se comprueban mediante sus tareas de QA y se demuestran en la revisión del sprint cuando estén disponibles.
4. En la revisión de sprint se actualizan la matriz, los defectos pendientes y la evidencia. La aceptación de un documento acredita el entregable documental. La aceptación del producto exige su propia evidencia.

## 3. Controlar la calidad del producto

Cada fila indica la prueba, su evidencia y la dependencia para cerrar el RNF. **Parcial** significa que existe evidencia de alguno de los controles del requisito. **Pendiente** significa que el criterio aún requiere una ejecución o medición. **Verificado** exige evidencia de todos los criterios aplicables. Cada ejecución debe guardar el ID del RNF y de la historia o caso, fecha, SHA, ambiente y versiones, datos de prueba, resultado esperado y observado, responsable y referencia a Jira o al informe.

| RNF | Prueba de producto y evidencia a conservar | Tipo | Estado al corte y condición para completar |
|---|---|---|---|
| RNF01 | Con cuentas sintéticas, revisar el formato de hash y probar la matriz de permisos por módulo, sesión y rol según QA-01 a QA-08, QA-10 y QA-24. Confirmar redirecciones y versión TLS en el despliegue. Guardar el reporte de configuración y la matriz de resultados sin datos de cuenta. | Inspección | **Parcial.** La suite base acredita grupos, protección del inicio y autenticación básica. Quedan permisos completos, política de almacenamiento y HTTPS/TLS del entorno de producción. QA de HU01/HU02 y responsable de despliegue. |
| RNF02 | En un despliegue de QA representativo, ejecutar las consultas de horario con 200 usuarios concurrentes y medir el p95 en una ventana estable. Registrar duración, concurrencia efectiva, mezcla de consultas, muestra y errores. Medir por separado el tiempo de generación de un período desde el envío hasta que persista la propuesta. Conservar protocolo y datos acordados, registro de carga y tiempos. | Inspección | **Pendiente.** Requiere consultas HU14 y motor HU10 disponibles, datos acordados y entorno instrumentado. SIPAD-92 aporta un conjunto pequeño para pruebas funcionales. El volumen de la prueba de carga se acuerda aparte. |
| RNF03 | Supervisar una operación representativa del servicio durante un mes de planificación. Calcular `100 × (minutos evaluables − minutos de indisponibilidad) / minutos evaluables`. Registrar la ventana, el historial de incidentes y los avisos que justifiquen exclusiones. Los intervalos sin cobertura de monitoreo se documentan como evidencia incompleta. | Inspección | **Pendiente.** Requiere despliegue, monitoreo activo y ventana mensual completa. Responsable de despliegue y QA. |
| RNF04 | Dar el mismo escenario a cinco usuarios nuevos. Medir desde la consigna hasta el guardado verificable de la disponibilidad. Registrar éxito sin ayuda y tiempo por persona con identificador anónimo. Revisar el idioma y la adaptación de la interfaz en web y móvil. | Inspección | **Pendiente.** Requiere flujo HU07 utilizable y cinco participantes. QA de HU07 y PO. |
| RNF05 | Ejecutar las consultas y filtros en las dos últimas versiones estables de cada navegador al día de la prueba y en la vista de 360 px, además de la vista de escritorio. Registrar versión, sistema, ancho, resultado y severidad de defectos. | Inspección | **Pendiente.** Requiere HU14 y sus filtros en un despliegue de QA. QA de HU14. |
| RNF06 | Revisar cadencia, cifrado y retención de respaldos. Restaurar un respaldo en una base aislada. Medir RPO como diferencia entre la hora del incidente simulado y el último dato recuperado. Medir RTO desde el inicio del incidente simulado hasta volver a prestar el servicio validado. Contrastar registros de control y conservar el acta de restauración. | Inspección | **Pendiente.** Requiere política de respaldo implementada, historial de ejecución y restauración por período. La conservación de un registro al repetir una migración es evidencia distinta. Responsable de base y QA. |
| RNF07 | Ejecutar pruebas en los motores aplicables y medir la cobertura de líneas de la lógica de negocio. Fijar los módulos incluidos y exclusiones técnicas en el reporte para comparar sprints. Revisar evidencia de PR aprobado y estructura modular. | Inspección | **Parcial.** Existe evidencia de PR revisado y 14/14 pruebas en SQLite y PostgreSQL 16 sobre `f977b73`. La suite aprobada no proporciona un porcentaje de cobertura. Pendiente medir ≥ 60 % con informe y alcance explícito. |
| RNF08 | Probar el contrato versionado y documentado con un cliente de integración. Dar de alta un segundo campus mediante datos o configuración y verificar que sus registros operen en el campus correspondiente, conservando el mismo SHA. Guardar contrato, resultados y configuración desensibilizada. | Inspección | **Pendiente.** La verificación por campus se puede ejecutar con HU03/HU06 (QA-13 y QA-22). La verificación del contrato depende de que la API esté disponible. Si la integración queda fuera del MVP, registrar ese alcance y mantener separado el resultado por campus. |
| RNF09 | Con registros sintéticos y roles de prueba autorizados, comprobar visibilidad por rol, revisar que logs y errores no contengan datos sensibles en claro y verificar la bitácora de cambios relevantes (QA-09 y QA-10). Guardar una muestra anonimizada de eventos con actor, fecha, acción y entidad. | Inspección | **Pendiente.** Requiere permisos, eventos de bitácora y logs representativos. QA de HU02 puede verificar su bitácora aunque HU19 sea secundaria. La evidencia técnica respalda los criterios de producto y no equivale por sí sola a una evaluación legal. |

**Evidencia vigente.** La [revisión de cierre del Sprint 2](../../sprint2/qa/evidencia_pruebas_cierre_sprint2.md) documenta 14/14 pruebas en cada motor y conserva el resultado de la segunda migración. El [plan SIPAD-49](../../sprint2/qa/plan_pruebas_SIPAD-49.md) contiene los casos funcionales y de regresión. Al corte hay **0 RNF totalmente verificados, 2 con evidencia parcial y 7 pendientes**.

## 4. Métricas por sprint

El Scrum Master y QA consolidan el corte de cada sprint con el tablero, los PR y los resultados adjuntos. Los indicadores de proceso sirven para seguimiento. Los umbrales del producto siguen siendo los de la sección 1. Si el denominador es cero, el indicador se registra como no aplicable. Si una ejecución está pendiente, se registra sin resultado.

| Indicador | Cálculo y evidencia |
|---|---|
| Historias terminadas | Historias con DoD cumplida / historias comprometidas al corte. Tablero y criterios aceptados. |
| PR revisados | PR integrados con revisión independiente / PR integrados del sprint. GitHub y vínculo Jira. Objetivo de proceso: 100 %. |
| Ejecución de aceptación | Casos ejecutados / casos planificados. Informar aparte aprobados, fallidos, bloqueados y no ejecutados. |
| Suite por motor | Pruebas aprobadas / pruebas ejecutadas en SQLite y PostgreSQL 16, con SHA y entorno para cada corrida. |
| Defectos | Abiertos y cerrados por severidad y reabiertos. Cierre con evidencia de la nueva prueba. |
| Avance de RNF | Recuento de verificados, parciales y pendientes sobre 9. Los pendientes incluyen dependencia y responsable. |

| Sprint | Evidencia y punto de control |
|---|---|
| Sprint 1 | Línea base de requisitos y matriz de criterios RNF. Evidencia documental en SIPAD-18 y en el Documento Visión. |
| Sprint 2 | Plan SIPAD-49, prototipos y evidencia base de 14/14 pruebas por motor. Se conserva el alcance limitado de esa evidencia. |
| Sprint 3 | Matriz SIPAD-107, PR revisados, QA por historia y primeros resultados del motor y catálogos. Registrar cobertura, defectos y mediciones disponibles al corte de SIPAD-121/SIPAD-88. |
| Sprint 4 | Pruebas integrales de SIPAD-110, consulta del horario, resultados de rendimiento y controles operativos cuando el entorno lo permita. Informar cualquier verificación que siga pendiente en el cierre. |

## 5. Costo de la calidad

Registrar horas, actividad, causa e incidencia. Si se estima un costo monetario, multiplicar las horas por la tarifa acordada y explicar el supuesto. Esta matriz no asigna importes sin evidencia.

| Clasificación | Ejemplo SIPAD | Qué registrar |
|---|---|---|
| Conformidad · prevención | Acordar con el PO la matriz de roles o las reglas de horarios antes de programar. | Horas de preparación y revisión de criterios. |
| Conformidad · evaluación | Revisar PR, ejecutar pruebas sobre ambos motores o ensayar una restauración. | Horas de QA, ejecución y uso del entorno. |
| No conformidad · falla interna | Corregir un choque de aula o una migración defectuosa detectados antes de la entrega. | Horas de análisis, corrección y regresión. |
| No conformidad · falla externa | Resolver una publicación incorrecta o una caída detectada después de la entrega. | Horas de atención, restauración y corrección. Registrar el impacto observado. |
