# Contenido del Sprint 4 (corte del 10/12/2026). Se usa en el Documento Visión final y en el Informe del Sprint 4.
# Estructura: ('sec', titulo) = sección; ('sub', titulo) = subsección; ('p', texto); ('pend', texto);
# ('tabla', clave, titulo, encabezados, filas, anchos, nota); ('fig', clave, titulo, png, nota); ('figpend', clave, titulo, que).
# {T:clave} y {F:clave} se reemplazan por el número de tabla o figura de cada documento.

CORTE = '11/12/2026'
IMG = '/tmp/dv5/img'

HU_S4 = [
    ('HU12', 'Ajustar horario manualmente (SIPAD-34)', 'SIPAD-123 · Wilson Muñoz', 'SIPAD-124 · Cristian David Mejía', 'SIPAD-125 · Alejandro Salgado', '#117, #127'),
    ('HU13', 'Aprobar y publicar horario (SIPAD-35)', 'SIPAD-126 · Christian Cela', 'SIPAD-127 · Cristian David Mejía', 'SIPAD-128 · Alejandro Salgado', '#124, #120'),
    ('HU14', 'Consultar mi horario (SIPAD-37)', 'SIPAD-129 · Christian Cela', 'SIPAD-130 · Cristian David Mejía', 'SIPAD-131 · Alejandro Salgado', '#125, #119'),
]

TRANSV = [
    ('SIPAD-146', 'Revisión visual móvil de las pantallas de HU12, HU13 y HU14 contra los wireframes', 'Steven Montenegro (Frontend)', '08/12', '—'),
    ('SIPAD-147', 'Confirmación en las acciones que cambian datos o estados', 'Cristian David Mejía (Frontend)', '08/12', '#129'),
    ('SIPAD-148', 'Accesibilidad base de las pantallas (teclado, foco visible, títulos y tablas)', 'Cristian David Mejía (Frontend)', '08/12', '#130'),
    ('SIPAD-149', 'Datos de demostración y estado vacío del ajuste de horario', 'Christian Cela (Backend)', '08/12', '#128'),
    ('SIPAD-150', 'Tarjetas de Inicio sin la línea «Responsable»', 'Alejandro Salgado (QA)', '09/12', '#126'),
    ('SIPAD-153', 'Restricción de Mi horario del estudiante a su carrera y nivel (decisión del PO del 08/12)', 'Wilson Muñoz (Backend)', '09/12', '#134, #137'),
    ('SIPAD-155', 'Corrección del resaltado del menú lateral', 'Wilson Muñoz (Backend)', '09/12', '#136'),
    ('SIPAD-110', 'Pruebas integrales del MVP y correcciones por perfil', 'Alejandro Salgado (QA)', '09/12', '#121, #132, #133, #116'),
    ('SIPAD-111', 'Integración documental final del proyecto', 'Paúl Morales (Scrum Master)', '11/12', 'Este documento'),
    ('SIPAD-112', 'Exposición final y presentación del sistema funcionando', 'Paúl Morales (Scrum Master)', '11/12', '—'),
    ('SIPAD-152', 'Guía rápida de usuario por perfil (manual de usuario)', 'Paúl Morales (Scrum Master)', '11/12', '—'),
    ('SIPAD-89', 'Entrega del Sprint 4 en Blackboard', 'Paúl Morales (Scrum Master)', '11/12', '—'),
]

ALCANCE = [
    ('HU01–HU08', 'Acceso, usuarios y roles, estructura institucional, planes y cursos, período y jornadas, docentes, disponibilidad, aulas', 'Incluidas', 'Certificadas por QA en el Sprint 3 (SIPAD-103)'),
    ('HU09', 'Cargar demanda académica', 'Incluida con alcance ajustado', 'Registro manual de la demanda; la importación desde Excel pasa al backlog (SIPAD-151, CC-07)'),
    ('HU10–HU11', 'Generar propuesta de horario y detectar choques', 'Incluidas', 'Certificadas por QA en el Sprint 3'),
    ('HU12', 'Ajustar horario manualmente', 'Incluida', 'Bloquea los movimientos fuera de la disponibilidad del docente (CC-08)'),
    ('HU13', 'Aprobar y publicar horario', 'Incluida', 'Dirección aprueba o rechaza solo los horarios de sus carreras; Coordinación publica. Límite conocido: Dirección puede consultar la demanda y generar propuestas de otras carreras (SIPAD-154, CC-13)'),
    ('HU14', 'Consultar mi horario', 'Incluida', 'Docentes y Coordinación consultan el horario publicado; el estudiante solo ve el de su carrera y nivel, según su ficha (CC-12). Descarga directa en PDF (CC-09)'),
    ('HU16', 'Configurar reglas de asignación', 'Incluida', 'Certificada por QA en el Sprint 3'),
    ('HU19', 'Consultar bitácora de auditoría', 'Parcial', 'Las acciones se registran y Administración las consulta desde el panel de administración de Django; sin pantalla propia (CC-10)'),
    ('HU15, HU17, HU18, HU20', 'Reporte de carga y costo, sincronización con el sistema académico, notificaciones e indicadores', 'Fuera del MVP', 'Quedan en el backlog del producto con su wireframe (CC-10)'),
]

QA = [
    ('RG-08 · HU12', 'Bloqueo fuera de la disponibilidad docente, choques en tiempo real, Deshacer y guardado', 'Local: 248/248 en PostgreSQL 16 y 39/39 dirigidas en SQLite. Render (07/12 y 08/12): bloqueo con aviso, choque marcado, Deshacer y horario publicado no editable', 'Conforme; SIPAD-125 Finalizada (08/12)'),
    ('RG-06 · HU13', 'Rechazo con observación, nueva versión, aprobación por Dirección y publicación por Coordinación, con cuentas separadas', 'Render (08/12): Dirección solo ve sus carreras (403 fuera de su alcance), el rechazo sin observación conserva el estado y Coordinación publica. El PR #132 quitó los falsos choques al reemplazar una publicación', 'Conforme; SIPAD-128 Finalizada y HU13 cerrada (10/12)'),
    ('RG-07 · HU14', 'Consulta del horario publicado con filtros y PDF', 'El PR #133 descarga el PDF directo desde SIPAD: una página para un horario corto, sin hojas vacías, y todas las asignaciones en horarios extensos. 317 casos por motor sin fallos. Revalidado en Render (09/12)', 'Conforme; SIPAD-131 Finalizada (09/12)'),
    ('SIPAD-153 · HU14', 'Estudiante limitado a su carrera y nivel en pantalla, PDF y API, incluida la cuenta Estudiante + Docente', 'Local: 350 casos en SQLite (347 aprobados, 3 omitidos) y 54 específicos tras el ajuste del #137. Render (10/12, despliegue 18d4aa2): solo su carrera y nivel en las tres vías; la cuenta solo Docente conserva su consulta; sin ficha, aviso y API vacía', 'Conforme; SIPAD-153 y HU14 cerradas (10/12)'),
    ('HU09 · registro manual', 'Registro de la demanda y generación de paralelos', 'Render (09/12): registro DEMO-ICD101 con P01 y P02 de 17 cupos, conservado al filtrar y recargar', 'Conforme; SIPAD-31 Finalizada (09/12)'),
    ('RG-02 · HU09', 'Importación de la demanda desde Excel con carga parcial', 'No se ejecuta: la importación no forma parte del MVP', 'Pasa al backlog (SIPAD-151) por decisión del PO'),
    ('SIPAD-155', 'Resaltado único del menú lateral', '321 casos en SQLite (318 aprobados, 3 omitidos). Render (09/12) en escritorio y móvil', 'Conforme; Finalizada (09/12)'),
    ('SIPAD-147 y 148', 'Confirmaciones de estado y accesibilidad base', '308 y 309 casos por motor; 82 rutas y 162 vistas por perfil; contraste 10,64:1 y 5,74:1. Revalidadas en Render (08/12)', 'Conformes; Finalizadas'),
    ('SIPAD-149 y 150', 'Datos DEMO, estado vacío y tarjetas de Inicio', '20/20 por motor sin duplicar versiones; 27/27 dirigidas con permisos por perfil', 'Conformes en Render; Finalizadas'),
]

METRICAS = [
    ('1', 'Cumplimiento del plazo', 'SPI = tareas finalizadas con vencimiento al corte / tareas que debían estar finalizadas', '0,95', '1,00 (18 de 18 con vencimiento hasta el 09/12); SIPAD-110 quedó finalizada el 10/12 con la integración del informe de QA (PR #116)'),
    ('2', 'Cumplimiento del costo', 'CPI = horas presupuestadas del trabajo terminado / horas reales', '0,95', 'Sin medición: el equipo no registró horas reales en Jira'),
    ('3', 'Avance del Sprint', 'Tareas finalizadas / tareas del Sprint', '0,90 al cierre', '0,92 (24 de 26) al 11/12; las 2 restantes son la guía de usuario y la entrega en Blackboard, que se cierran con la subida (26 de 26 = 1,00)'),
    ('4', 'Historias del MVP terminadas', 'Historias del MVP en estado Finalizada en Jira con la Definición de Hecho cumplida (criterios de aceptación verificados por QA, PR integrado en develop y validación en Render) / historias del MVP comprometidas al corte. Una historia aceptada con salvedad del PO cuenta como no terminada y se explica aparte. Cumple ≥ 0,90; parcial 0,70 a 0,89; no cumple < 0,70', '0,90', '1,00 (15 de 15), cumple: HU09, HU12, HU13 y HU14 se cerraron entre el 09/12 y el 10/12 con QA en Render'),
    ('5', 'Pull Requests con revisión independiente', 'PR integrados en develop en el período medido con aprobación del QA registrada en el propio PR, con su evidencia de pruebas / PR integrados en develop en el mismo período. Los PR del propio QA y los de solo documentación cuentan en el denominador y se explican como excepción; los absorbidos por otro PR no se cuentan. Cumple ≥ 0,90; parcial 0,70 a 0,89; no cumple < 0,70', '0,90', '0,75 (12 de 16), parcial: no alcanza la meta de 0,90. #127, #132 y #133 son del QA y no tuvieron revisión técnica de otro integrante (se integraron con sus pruebas como evidencia y aprobación de proceso del Scrum Master); #123 es solo documentación'),
    ('6', 'Pruebas automatizadas aprobadas', 'Pruebas aprobadas / pruebas ejecutadas en la corrida completa de la suite de Django sobre el commit de corte de develop, medida por motor (SQLite local y PostgreSQL 16). Las omitidas por diseño no entran en el denominador y se informan aparte; todo fallo se registra en Jira con su causa. Cumple ≥ 0,98; parcial 0,95 a 0,97; no cumple < 0,95', '0,98', '1,00 por motor, cumple: SQLite 347 de 347 ejecutadas y PostgreSQL 16 316 de 316 (PR #133). Al corte del 10/12/2026, la suite automatizada de SIPAD tiene 350 pruebas. La corrida completa sobre develop 18d4aa2, en SQLite local, terminó sin fallos: 347 aprobadas y 3 omitidas por diseño (2 de bloqueo por fila, que SQLite no admite, y 1 provisional que se reemplazó por el flujo de SIPAD-126). Producción usa PostgreSQL en Render: la última corrida completa en PostgreSQL 16 fue la del PR #133 (09/12), con 317 pruebas (316 aprobadas y 1 omitida), y QA validó en Render el despliegue 18d4aa2 con datos DEMO.'),
    ('7', 'Cobertura de la lógica de negocio', 'Líneas cubiertas / líneas de la lógica de negocio', '0,60', 'No se midió; queda como trabajo futuro'),
    ('8', 'Defectos críticos abiertos', 'Número de defectos críticos sin resolver', '0', '0: los hallazgos menores (hoja vacía del PDF, resaltado del menú y falsos choques al reemplazar) se corrigieron con los PR #133, #136 y #132'),
]

RNF = [
    ('RNF01', 'Seguridad', 'Cumple en lo verificado', 'HTTPS de Render, contraseñas con hash de Django, matriz de acceso por rol (109 solicitudes), límite por carrera en HU13 y alcance del estudiante por su ficha en pantalla, PDF y API'),
    ('RNF05', 'Compatibilidad', 'Parcial', 'Chrome de escritorio y vista de 390 px en cada PR; faltan Edge y Firefox'),
    ('RNF07', 'Mantenibilidad', 'Parcial', 'Todo cambio por rama y PR revisado; cobertura sin medir'),
    ('RNF09', 'Confidencialidad y trazabilidad', 'Cumple en lo verificado', 'Bitácora de envío, aprobación y publicación verificada en Render'),
    ('RNF02, RNF03, RNF04, RNF06, RNF08', 'Desempeño, disponibilidad, usabilidad, recuperabilidad e interoperabilidad', 'Pendiente', 'Requieren mediciones fuera del alcance del curso; pasan al trabajo futuro'),
]

RIESGOS = [
    ('R01', 'El desarrollo del Sprint 3 no se completa a tiempo', 'Cerrado (02/12)', 'El Sprint 3 se entregó el 02/12 y lo pendiente pasó al Sprint 4 con registro'),
    ('R02', 'Integrantes con baja disponibilidad no entregan a tiempo', 'Activado y mitigado', 'Plazos del mismo día, reasignación al compañero del mismo rol con constancia en Jira (CC-11) y apoyo entre pares en SIPAD-153'),
    ('R04', 'La revisión de QA se vuelve cuello de botella', 'Mitigado', 'El QA revisó 16 PR del Sprint 4; los PR del propio QA se aprobaron por proceso con evidencia escrita'),
    ('R05', 'Conocimiento concentrado en pocas personas', 'Activado y mitigado', 'Ausencia del QA el 05/12 y en la presentación del 12/12: deja por escrito sus evidencias y una guía por perfil; el Scrum Master proyecta los cinco perfiles'),
    ('R07', 'Diferencias entre SQLite y PostgreSQL', 'Mitigado', 'Pruebas en SQLite y PostgreSQL 16 (última corrida completa en PostgreSQL: PR #133, 09/12) y validación del despliegue final en Render sobre PostgreSQL'),
    ('R08', 'Credenciales de la base externa en el README', 'Mitigado; falta confirmar la revocación', 'Base externa sin uso desde el cambio a Render'),
    ('R10', 'Conflictos al integrar ramas en develop', 'Activado y mitigado (06/12)', 'Los autores actualizaron #119 y #120 con develop y el QA renovó la aprobación'),
    ('R11', 'Cambios de alcance cerca de la entrega', 'Activado y gestionado', 'Decisiones del PO registradas como CC-07 a CC-13; congelamiento del código el 10/12 a las 12:00'),
    ('R12', 'Error en la entrega de Blackboard (un solo intento)', 'Abierto hasta la entrega', 'Lista de verificación de SIPAD-89 y entrega el 11/12, dos días antes del límite'),
    ('R17', 'Render gratuito se suspende y su base vence el 28/12/2026', 'Abierto', 'Abrir el sitio minutos antes de la presentación; el vencimiento es posterior al cierre del curso'),
    ('R18', 'Correos de Brevo pueden llegar a spam', 'Aceptado', 'La entrega real funcionó en las pruebas'),
    ('R19', 'La importación desde Excel no llega al MVP', 'Materializado y cerrado (07/12)', 'Aceptar: el PO aprobó el registro manual y la importación pasa al backlog (SIPAD-151)'),
    ('R20', 'Faltan las pruebas de permisos con cuentas separadas en Render', 'Cerrado (08/12)', 'QA repitió RG-06 con cuentas de un solo rol; Dirección solo decide sobre sus carreras'),
    ('R21', 'El PDF agrega una hoja vacía en la vista previa de Chrome', 'Cerrado (09/12)', 'Descarga directa del PDF desde SIPAD (PR #133), sin hojas vacías'),
    ('R22', 'El Acta compromete manual de usuario y capacitación sin tarea en Jira', 'Cerrado (10/12)', 'El PO aprobó la guía rápida por perfil (SIPAD-152); la presentación final sirve de capacitación'),
    ('R23', 'Sprint 4 de siete días, más corto que los anteriores (de 14 a 15 días)', 'Materializado y gestionado', 'Congelamiento del código el 10/12, prioridad al flujo completo y declaración de lo no incluido como mejora futura'),
]

CAMBIOS = [
    ('CC-07', '01/12 y 07/12/2026', 'La importación de la demanda desde Excel (HU09) pasa al backlog; el MVP usa el registro manual', 'Aceptado (07/12)', 'SIPAD-31, SIPAD-151'),
    ('CC-08', '07/12/2026', 'El ajuste manual (HU12) bloquea los movimientos fuera de la disponibilidad del docente, avisa y conserva la posición', 'Aceptado', 'SIPAD-34, SIPAD-124, PR #127'),
    ('CC-09', '07/12/2026', 'La consulta del horario (HU14) incluye a docentes y estudiantes, con descarga en PDF', 'Aceptado', 'SIPAD-37, SIPAD-130, PR #119, #133'),
    ('CC-10', '07/12/2026', 'HU15, HU17, HU18 y HU20 quedan fuera del MVP; HU19 se entrega como consulta por Administración', 'Aceptado', 'SIPAD-38 a SIPAD-42'),
    ('CC-11', '05/12 y 07/12/2026', 'Mejoras de UX de la clase del 05/12 (SIPAD-147 a 149) y su asignación por rol', 'Aceptado', 'SIPAD-147, 148, 149'),
    ('CC-12', '08/12 y 09/12/2026', 'El estudiante solo consulta el horario de su carrera y nivel, según su ficha, en pantalla, PDF y API, también si tiene el rol Docente', 'Aceptado e implementado (10/12)', 'SIPAD-37, SIPAD-153, PR #134, #137'),
    ('CC-13', '09/12/2026', 'Dirección conserva la consulta de la demanda y la generación de propuestas de otras carreras; aprobar y rechazar sigue limitado a sus carreras', 'Aceptado sin cambio de código (límite conocido)', 'SIPAD-154'),
    ('CC-14', '11/12/2026', 'Metas de la matriz de calidad ajustadas por pedido de la docente (medibles y alcanzables); el resultado del Sprint 4 no cambia', 'Aplicado (11/12)', 'Metricas_de_Calidad_SIPAD.xlsx y Documento Visión'),
]

RENDER = [
    ('Servicio web', 'Django 5.2 con Gunicorn y WhiteNoise, Python 3.12', 'Despliegue automático en cada merge a develop (Blueprint render.yaml)'),
    ('Base de datos', 'PostgreSQL administrado por Render (plan gratuito)', 'Vence el 28/12/2026, después del cierre del curso'),
    ('Correo', 'API HTTPS de Brevo (plan gratuito)', 'Recuperación de contraseña y confirmación de disponibilidad (CC-05)'),
    ('Configuración', 'Variables de entorno en Render; DEBUG desactivado', 'Las claves no se guardan en el repositorio'),
    ('Verificación', 'Comprobación de estado en /login/', 'Render conserva el último despliegue válido si uno falla'),
]

TAREAS = [
    ('SIPAD-31', 'HU09 - Cargar demanda académica', 'Edwin Baque', '07/12', 'Finalizada'),
    ('SIPAD-34', 'HU12 - Ajustar horario manualmente', 'Steven Montenegro', '—', 'Finalizada'),
    ('SIPAD-35', 'HU13 - Aprobar y publicar horario', 'Steven Montenegro', '—', 'Finalizada'),
    ('SIPAD-37', 'HU14 - Consultar mi horario', 'Steven Montenegro', '—', 'Finalizada'),
    ('SIPAD-118', 'HU12 - Wireframes web y móvil', 'Steven Montenegro', '04/12', 'Finalizada'),
    ('SIPAD-123', 'HU12 UT3 - Ajuste manual con validación de choques', 'Wilson Muñoz', '07/12', 'Finalizada'),
    ('SIPAD-124', 'HU12 UT5 - Pantalla de ajuste manual', 'Cristian David Mejía', '08/12', 'Finalizada'),
    ('SIPAD-125', 'HU12 UT6 - Pruebas de QA (ajuste manual)', 'Alejandro Salgado', '09/12', 'Finalizada'),
    ('SIPAD-126', 'HU13 UT3 - Flujo de estados: aprobar, rechazar y publicar', 'Christian Cela', '07/12', 'Finalizada'),
    ('SIPAD-127', 'HU13 UT5 - Pantalla de aprobar y publicar', 'Cristian David Mejía', '08/12', 'Finalizada'),
    ('SIPAD-128', 'HU13 UT6 - Pruebas de QA (aprobar y publicar)', 'Alejandro Salgado', '09/12', 'Finalizada'),
    ('SIPAD-129', 'HU14 UT3 - Consulta del horario publicado', 'Christian Cela', '07/12', 'Finalizada'),
    ('SIPAD-130', 'HU14 UT5 - Pantalla de consulta de mi horario', 'Cristian David Mejía', '08/12', 'Finalizada'),
    ('SIPAD-131', 'HU14 UT6 - Pruebas de QA (consultar horario)', 'Alejandro Salgado', '09/12', 'Finalizada'),
    ('SIPAD-146', 'Revisión visual móvil de HU12, HU13 y HU14', 'Steven Montenegro', '08/12', 'Finalizada'),
    ('SIPAD-147', 'UX: confirmación en acciones que cambian datos', 'Cristian David Mejía', '08/12', 'Finalizada'),
    ('SIPAD-148', 'Accesibilidad base de las pantallas', 'Cristian David Mejía', '08/12', 'Finalizada'),
    ('SIPAD-149', 'Datos de demostración y estado vacío', 'Christian Cela', '08/12', 'Finalizada'),
    ('SIPAD-150', 'Inicio: quitar «Responsable» de las tarjetas', 'Alejandro Salgado', '09/12', 'Finalizada'),
    ('SIPAD-153', 'Restringir Mi horario del estudiante a su carrera y nivel', 'Wilson Muñoz', '09/12', 'Finalizada'),
    ('SIPAD-155', 'Error: el menú resalta dos opciones a la vez', 'Wilson Muñoz', '09/12', 'Finalizada'),
    ('SIPAD-110', 'Pruebas integrales del MVP', 'Alejandro Salgado', '09/12', 'Finalizada'),
    ('SIPAD-111', 'Integración documental final', 'Paúl Morales', '11/12', 'Finalizada'),
    ('SIPAD-112', 'Exposición final y presentación del sistema', 'Paúl Morales', '11/12', 'Finalizada'),
    ('SIPAD-152', 'Guía rápida de usuario por perfil', 'Paúl Morales', '11/12', 'Por hacer'),
    ('SIPAD-89', 'Entrega en Blackboard del Sprint 4', 'Paúl Morales', '11/12', 'Por hacer'),
]

RESP = [
    ('Christian Cela', 'Backend', 3, 0, 0, 0),
    ('Wilson Muñoz', 'Backend', 3, 0, 0, 0),
    ('Cristian David Mejía', 'Frontend', 5, 0, 0, 0),
    ('Steven Montenegro', 'Frontend', 5, 0, 0, 0),
    ('Alejandro Salgado', 'QA y arquitectura', 5, 0, 0, 0),
    ('Edwin Baque', 'Product Owner', 1, 0, 0, 0),
    ('Paúl Morales', 'Scrum Master', 2, 0, 0, 2),
]

PRS = [
    ('#117', 'SIPAD-124', 'Pantalla de ajuste manual de horario', 'Cristian David Mejía', '05/12', 'Integrado (QA)'),
    ('#122', '—', 'Entrega del Sprint 3: develop a main', 'Paúl Morales', '06/12', 'Integrado en main'),
    ('#123', 'SIPAD-111', 'Carpeta del Sprint 4 y minuta de arranque', 'Paúl Morales', '06/12', 'Integrado'),
    ('#124', 'SIPAD-126', 'Flujo de estados del horario', 'Christian Cela', '07/12', 'Integrado (QA)'),
    ('#125', 'SIPAD-129', 'Consulta del horario publicado', 'Christian Cela', '07/12', 'Integrado (QA)'),
    ('#121', 'SIPAD-110', 'Correcciones del QA integral por perfiles', 'Paúl Morales', '07/12', 'Integrado (QA)'),
    ('#119', 'SIPAD-130', 'Pantalla Mi horario', 'Cristian David Mejía', '07/12', 'Integrado (QA)'),
    ('#126', 'SIPAD-150', 'Tarjetas de Inicio sin «Responsable»', 'Paúl Morales', '07/12', 'Integrado (QA)'),
    ('#127', 'SIPAD-34', 'Bloqueo de ajustes fuera de la disponibilidad docente', 'Alejandro Salgado', '07/12', 'Integrado (aprobación de proceso)'),
    ('#120', 'SIPAD-127', 'Pantalla de aprobar y publicar horario', 'Cristian David Mejía', '07/12', 'Integrado (QA)'),
    ('#128', 'SIPAD-149', 'Datos de demostración y estado vacío', 'Christian Cela', '07/12', 'Integrado (QA)'),
    ('#129', 'SIPAD-147', 'Confirmaciones pendientes', 'Cristian David Mejía', '07/12', 'Integrado (QA)'),
    ('#130', 'SIPAD-148', 'Accesibilidad base', 'Cristian David Mejía', '07/12', 'Integrado (QA)'),
    ('#132', 'SIPAD-127', 'Sin falsos choques al reemplazar un horario publicado', 'Alejandro Salgado', '08/12', 'Integrado (aprobación de proceso)'),
    ('#133', 'SIPAD-131', 'Descarga directa del PDF de Mi horario', 'Alejandro Salgado', '08/12', 'Integrado (aprobación de proceso)'),
    ('#136', 'SIPAD-155', 'Resaltado único del menú lateral', 'Wilson Muñoz', '09/12', 'Integrado (QA)'),
    ('#137', 'SIPAD-153', 'Ajuste de la cuenta Estudiante + Docente (hacia la rama del #134)', 'Alejandro Salgado', '09/12', 'Integrado en el #134'),
    ('#134', 'SIPAD-153', 'Estudiante limitado a su carrera y nivel', 'Wilson Muñoz', '10/12', 'Integrado (QA)'),
    ('#116', 'SIPAD-110', 'Informe de las pruebas integrales del MVP', 'Alejandro Salgado', '10/12', 'Integrado (aprobación de proceso)'),
    ('#138', 'SIPAD-111', 'Documentos finales y ajustes pedidos por la docente', 'Paúl Morales', '11/12', 'Integrado (QA)'),
    ('#139', 'SIPAD-112', 'Minuta del ensayo y la retrospectiva del Sprint 4', 'Paúl Morales', '11/12', 'Integrado (QA)'),
]

FUTURO = [
    ('SIPAD-151', 'Importación de la demanda desde Excel con reporte de errores por fila y carga parcial', 'Producto'),
    ('SIPAD-38 · HU15', 'Reporte de carga horaria y costo por docente', 'Producto'),
    ('SIPAD-40 · HU17', 'Sincronización con el sistema académico por API', 'Producto (depende de TI)'),
    ('SIPAD-41 · HU18', 'Notificaciones de publicación y cambios', 'Producto'),
    ('SIPAD-42 · HU19', 'Pantalla propia de consulta de la bitácora, fuera del panel de administración de Django', 'Producto'),
    ('SIPAD-154', 'Limitar la consulta de la demanda y la generación de propuestas de Dirección a sus carreras', 'Producto'),
    ('SIPAD-39 · HU20', 'Panel de indicadores', 'Producto'),
    ('RNF02, RNF03, RNF06', 'Pruebas de carga, monitoreo de disponibilidad y respaldo con restauración', 'Calidad'),
    ('RNF04, RNF07', 'Prueba de usabilidad con cinco usuarios y medición de cobertura (meta 60 %)', 'Calidad'),
    ('Infraestructura', 'Plan pagado de Render, dominio propio y correo con dominio institucional', 'Operación'),
]

C = []
A = C.append

A(('sec', 'Sprint 4: cierre del MVP, pruebas integrales y ambiente de producción'))
A(('sub', 'Objetivo y planificación del Sprint 4'))
A(('p', 'Objetivo: completar el MVP de SIPAD con el ajuste manual, la aprobación y publicación y la consulta del horario (HU12, HU13 y HU14), '
        'integrar todo en develop con pruebas de QA, desplegarlo en el ambiente de producción en Render y cerrar el proyecto con la documentación '
        'final y la exposición. El Sprint se abrió en Jira el 05/12/2026, al cerrar el Sprint 3, y termina el 11/12/2026; la entrega en Blackboard se '
        'sube ese día, dos días antes del límite de la plataforma (13/12/2026, 21:59), y la presentación final es en la tutoría del 12/12/2026. Con siete días, fue el Sprint más corto del proyecto (los tres anteriores duraron de 14 a 15 días); '
        'por eso el código se congeló el 10/12 a las 12:00 y lo que no alcanzó a entrar se declaró como mejora futura.'))
A(('p', 'Las tareas se asignan por rol, igual que en el Sprint 3: la lógica (UT3) al backend, las pantallas (UT5) al frontend, las pruebas (UT6) al QA y la '
        'aceptación de cada historia al Product Owner. La {T:hu} relaciona las historias del Sprint con sus unidades de trabajo y sus Pull Requests. '
        'Después de la clase de experiencia de usuario del 05/12 se revisó SIPAD en Render pantalla por pantalla y se agregaron tareas de mejora de '
        'interfaz y de preparación de la demostración ({T:transv}).'))
A(('tabla', 'hu', 'Historias de usuario del Sprint 4 y unidades de trabajo', ['HU', 'Historia', 'Lógica (UT3)', 'Pantalla (UT5)', 'Pruebas QA (UT6)', 'PR'],
   HU_S4, [750, 1822, 1750, 1800, 1800, 950],
   'Fuente: tablero SIPAD en Jira, Sprint 4. Los wireframes de HU12 (SIPAD-118), HU13 y HU14 se elaboraron en el Sprint 3. Elaboración propia.'))
A(('tabla', 'transv', 'Tareas de mejora, pruebas integrales y cierre del Sprint 4', ['Clave', 'Tarea', 'Responsable', 'Fecha', 'PR'],
   TRANSV, [1100, 3672, 2400, 850, 1050],
   'Fuente: tablero SIPAD en Jira, 11/12/2026. SIPAD-153 se asignó primero a Christian Cela y pasó a Wilson Muñoz, del mismo rol, el 09/12. Elaboración propia.'))

A(('sub', 'Alcance final del MVP'))
A(('p', 'Durante el Sprint, el Product Owner (Edwin Baque) cerró las decisiones de alcance que estaban abiertas desde el Sprint 3. Cada decisión se '
        'registró en Jira y en el control de cambios. La {T:alcance} resume qué historias forman parte del MVP que se presenta y qué queda en el '
        'backlog del producto.'))
A(('tabla', 'alcance', 'Alcance final del MVP por historia de usuario', ['Historias', 'Funcionalidad', 'Estado en el MVP', 'Observación'],
   ALCANCE, [1500, 3172, 1600, 2800],
   'Fuente: decisiones del Product Owner del 07/12 al 09/12/2026 registradas en Jira (SIPAD-31, 34, 37, 38 a 42, 153 y 154) y control de cambios CC-07 a CC-13. Elaboración propia.'))

A(('sub', 'Matriz de cronograma del Sprint 4'))
A(('p', 'La matriz de cronograma se actualiza desde el planificador Jira. La {T:crono} presenta el cronograma general del proyecto con el estado de cada '
        'etapa, la {F:gantt} el avance del Sprint 4 por paquete de trabajo y la {T:resp} el avance por responsable al corte del {CORTE}.'))
A(('tabla', 'crono', 'Cronograma general del proyecto', ['Etapa', 'Período', 'Objetivo', 'Entrega', 'Estado'], [
    ('Sprint 1', '24/10 – 07/11/2026', 'Visión, actores, requisitos, historias de usuario y Product Backlog', '08/11/2026', 'Finalizado'),
    ('Examen Parcial I', '14/11/2026', 'Exposición del diseño del sistema', '14/11/2026', 'Finalizado'),
    ('Sprint 2', '09/11 – 22/11/2026', 'Modelado y diseño del sistema y Acta de Constitución', '22/11/2026', 'Finalizado'),
    ('Sprint 3', '21/11 – 05/12/2026', 'Construcción de HU01 a HU11 y HU16; matrices de gestión; despliegue en Render', '02/12/2026', 'Finalizado'),
    ('Sprint 4', '05/12 – 11/12/2026', 'HU12 a HU14, pruebas integrales, documentación final y exposición', '11/12/2026 (límite 13/12)', 'Cerrado el 11/12; entrega en Blackboard pendiente'),
    ('Presentación final', '12/12/2026', 'Exposición y demostración del MVP en Render', '12/12/2026', 'Planificado'),
], [1500, 1700, 3172, 1600, 1100], 'Fuente: planificación de Sprints aprobada por el Product Owner y calendario de Blackboard. Elaboración propia.'))
A(('fig', 'gantt', 'Avance del Sprint 4 por paquete de trabajo (diagrama de Gantt, corte 10/12/2026)', IMG + '/gantt_s4.png',
   'Cada barra va del inicio del paquete a su último vencimiento; el relleno muestra la proporción de tareas finalizadas al corte. Fuente: Jira. Elaboración propia.'))
A(('tabla', 'resp', 'Avance del Sprint 4 por responsable', ['Responsable', 'Rol', 'Finalizadas', 'En revisión', 'En curso', 'Por hacer', 'Total'],
   [(a, b, str(c), str(d), str(e), str(f), str(c + d + e + f)) for a, b, c, d, e, f in RESP] + [('Total', '', '24', '0', '0', '2', '26')],
   [2172, 1900, 1100, 1100, 1000, 1000, 800],
   'Fuente: Jira, 11/12/2026 (tras el ensayo y la retrospectiva). Las historias HU12, HU13 y HU14 figuran a nombre de su responsable en Jira; su trabajo lo hicieron los responsables de cada unidad de trabajo. Elaboración propia.'))
A(('p', 'El 11/12/2026, 24 de las 26 tareas del Sprint están finalizadas, incluidas las cuatro historias del MVP que quedaban abiertas (HU09, HU12, HU13 y HU14), '
        'cerradas con las pruebas de QA en Render entre el 08/12 y el 10/12, el informe de las pruebas integrales (SIPAD-110), esta integración documental (SIPAD-111) y la '
        'preparación de la exposición (SIPAD-112), con la minuta del ensayo y la retrospectiva. Las dos restantes, la guía de usuario (SIPAD-152) y la entrega en Blackboard '
        '(SIPAD-89), se cierran con la subida de esta entrega.'))
A(('sub', 'Calidad: pruebas de QA por historia y pruebas integrales'))
A(('p', 'El QA del equipo (Alejandro Salgado) probó cada Pull Request antes de su integración y repitió en Render, que usa PostgreSQL, los casos '
        'de regresión del plan de pruebas (SIPAD-49). Las pruebas integrales del MVP (SIPAD-110) recorren el flujo completo: acceso por perfil, '
        'catálogos, disponibilidad, demanda, generación, ajuste, aprobación, publicación y consulta. La {T:qa} resume los resultados al {CORTE}; '
        'el informe completo está en docs/sprint4/pruebas_integrales.md (PR #116).'))
A(('tabla', 'qa', 'Resultados de QA del Sprint 4 por caso de prueba', ['Caso', 'Qué se probó', 'Resultado', 'Estado'],
   QA, [1250, 2500, 3422, 1900],
   'Fuente: comentarios de QA en Jira (SIPAD-31, 110, 125, 128, 131, 147 a 150, 153 y 155) y revisiones de los PR en GitHub. La combinación de #120, #127 y #128 pasó 68 de 68 pruebas dirigidas en cada motor antes de integrarse. Elaboración propia.'))
A(('p', 'La {T:met} actualiza las métricas de calidad del proyecto en el formato del curso, y la {T:rnf} el estado de los requisitos no funcionales '
        'de la matriz de calidad.'))
A(('tabla', 'met', 'Métricas de calidad al corte del Sprint 4', ['N.º', 'Qué se mide', 'Métrica', 'Meta', 'Resultado al 11/12'],
   METRICAS, [500, 1700, 2972, 800, 3100],
   'Fuente: Jira, GitHub y salida de la suite de pruebas de Django. Formato PUCP-PMBOK 8.1.3.2; el archivo completo se entrega como Metricas_de_Calidad_SIPAD.xlsx. Elaboración propia.'))
A(('tabla', 'rnf', 'Estado de los requisitos no funcionales al cierre', ['RNF', 'Característica', 'Estado', 'Evidencia'],
   RNF, [1600, 2000, 1800, 3672],
   'Fuente: Matriz de calidad del producto (SIPAD-107) y evidencias de QA del Sprint 4. Elaboración propia.'))
A(('p', 'Con estas pruebas el MVP queda sin defectos críticos abiertos. Lo que se dejó fuera por decisión del Product Owner no es un defecto: la importación '
        'desde Excel (SIPAD-151), el alcance de Dirección en la demanda y la generación (SIPAD-154) y la consulta de la bitácora sin pantalla propia se '
        'declaran como límites conocidos del MVP y como mejoras para una versión posterior.'))

A(('sub', 'Seguimiento de la matriz de riesgos'))
A(('p', 'La matriz de riesgos se revisó al cierre de cada Sprint. La {T:riesgo} presenta el estado de los riesgos que siguieron activos en el Sprint 4 '
        'y los cinco riesgos nuevos (R19 a R23). El análisis cuantitativo completo se entrega en Matriz_de_Riesgo_SIPAD.xlsx.'))
A(('tabla', 'riesgo', 'Seguimiento de riesgos en el Sprint 4', ['Cód.', 'Riesgo', 'Estado al 10/12', 'Respuesta aplicada o prevista'],
   RIESGOS, [600, 3100, 1900, 3472],
   'Fuente: Matriz de riesgos SIPAD (SIPAD-108), actualizada al 10/12/2026. R03, R06, R09, R13 a R16 se cerraron en el Sprint 3. Elaboración propia.'))

A(('sub', 'Gestión de cambios en el Sprint 4'))
A(('p', 'Los cambios del Sprint siguieron el procedimiento de SIPAD-109: solicitud en Jira, evaluación del impacto, decisión del Product Owner como '
        'patrocinador, registro y cierre con el Pull Request correspondiente. La {T:cambios} lista los cambios evaluados en el Sprint; el formato '
        'completo de cada reporte está en Control_de_Cambios_SIPAD.docx.'))
A(('tabla', 'cambios', 'Registro de cambios del Sprint 4', ['Código', 'Fecha', 'Cambio', 'Decisión', 'Seguimiento en Jira'],
   CAMBIOS, [950, 1300, 3622, 1300, 1900],
   'Fuente: comentarios de decisión del Product Owner registrados en Jira. Elaboración propia.'))

A(('sub', 'Ambiente de producción en Render'))
A(('p', 'SIPAD funciona en la nube en https://sipad-r58s.onrender.com. Render toma el código de la rama develop del repositorio y lo despliega solo '
        'cada vez que se integra un Pull Request aprobado, sin pasos manuales; así, lo que se prueba en Render es exactamente lo integrado. La '
        '{T:render} describe los componentes del despliegue y las figuras {F:inicio} a {F:mihorario} muestran el sistema en producción con los '
        'datos de demostración (capturas del 07/12/2026).'))
A(('tabla', 'render', 'Componentes del ambiente de producción', ['Componente', 'Tecnología', 'Observación'],
   RENDER, [1700, 3372, 4000],
   'Fuente: render.yaml del repositorio y configuración del servicio en Render. Elaboración propia.'))
A(('fig', 'inicio', 'Inicio de SIPAD en Render con las tarjetas por perfil', IMG + '/render_inicio.jpeg',
   'Cuenta de administración de la demostración, con los cuatro módulos que corresponden a sus roles. Captura del 07/12/2026.'))
A(('fig', 'ajuste', 'Ajuste manual del horario (HU12) en Render', IMG + '/render_ajuste.jpeg',
   'Borrador de Tecnologías de la Información, período 2027-2 DEMO, versión 2. Cada movimiento revisa los choques al instante. Captura del 07/12/2026.'))
A(('fig', 'aprob', 'Horario aprobado y publicado (HU13) en Render', IMG + '/render_aprobacion.jpeg',
   'Ingeniería de Software DEMO, versión 1, publicada sin choques de docente, aula ni paralelo. Captura del 07/12/2026.'))
A(('fig', 'mihorario', 'Consulta del horario publicado (HU14) en Render', IMG + '/render_mi_horario.jpeg',
   'Mi horario con filtros por carrera, nivel, paralelo, docente y aula, y descarga en PDF. Captura del 07/12/2026.'))

A(('sec', 'Gestión del Sprint 4'))
A(('sub', 'Herramienta planificadora: tareas del Sprint 4 en Jira'))
A(('p', 'La {T:tareas} lista las tareas del Sprint 4 con su responsable en Jira, su fecha y su estado al corte del {CORTE}.'))
A(('tabla', 'tareas', 'Tareas del Sprint 4 en Jira', ['Clave', 'Tarea', 'Responsable', 'Fecha', 'Estado'],
   TAREAS, [1100, 3972, 1950, 850, 1200],
   'Fuente: tablero SIPAD en Jira, Sprint 4, 11/12/2026. Elaboración propia.'))
A(('sub', 'Desarrollo del proyecto: Pull Requests del Sprint 4'))
A(('p', 'Todo el código del Sprint se integró por Pull Request desde una rama feature/SIPAD-XX hacia develop, con la aprobación de QA antes del merge y '
        'un comentario de constancia en GitHub y en la tarea de Jira. El 06/12 se integró develop en main con el cierre del Sprint 3 (PR #122). El código se congeló el 10/12 a las 12:00 con el merge del #134. '
        'La {T:prs} lista los Pull Requests del Sprint.'))
A(('tabla', 'prs', 'Pull Requests del Sprint 4', ['PR', 'Jira', 'Contenido', 'Autor', 'Fecha', 'Estado'],
   PRS, [650, 1100, 3022, 1800, 850, 1650],
   'Fuente: repositorio PaulMoralesG/sipad-uees en GitHub, 11/12/2026. Los #127, #132 y #133 son del QA del equipo y se aprobaron por proceso con su evidencia escrita; la excepción consta en cada PR y en su tarea de Jira. Elaboración propia.'))
A(('p', 'Con la entrega del 11/12 se integra develop en main por Pull Request, como al cierre de cada Sprint, y main queda con la versión 1.0 del MVP.'))
A(('sub', 'Evidencias del planificador en el Sprint 4'))
A(('p', 'El estado del Sprint en Jira se presenta en la {T:tareas} (tareas, responsables, fechas y estados), en la {T:resp} (avance por responsable) y en la '
        '{F:gantt} (cronograma por paquete de trabajo), tomadas del tablero al {CORTE}; la {F:gantt} conserva el corte del 10/12/2026. SIPAD-110 pasó a Finalizada el 10/12/2026 con la integración '
        'del informe de QA (PR #116), y SIPAD-111 y SIPAD-112 se finalizaron el 11/12/2026 con la minuta del ensayo y de la retrospectiva. SIPAD-89 (entrega en '
        'Blackboard) y SIPAD-152 (guía de usuario) se cierran con la subida a Blackboard.'))
A(('p', 'La {F:jtablero} muestra el tablero del Sprint 4, la {F:jbacklog} el backlog del proyecto y la {F:jcrono} la vista Cronograma con los cuatro Sprints, '
        'capturados el 11/12/2026. Los tableros de los Sprints 1, 2 y 3 se presentan en la gestión de cada Sprint. El tablero, el backlog y el cronograma pueden '
        'consultarse en vivo en el proyecto SIPAD de Jira (sipad-uees.atlassian.net), al que la docente tiene acceso, y en el panel «SIPAD – Avance del proyecto».'))
A(('fig', 'jtablero', 'Tablero del Sprint 4 en Jira', IMG + '/jira_tablero_s4.jpeg',
   'Tablero Scrum del Sprint 4 (05/12/2026 – 11/12/2026) con las columnas Por hacer, En curso, En revisión y Finalizada. Captura del espacio SIPAD en Jira, 11 de diciembre de 2026.'))
A(('fig', 'jbacklog', 'Backlog del proyecto en Jira', IMG + '/jira_backlog.jpeg',
   'Backlog del proyecto con el Sprint 4 y las tareas que lo componen, con su estado y su responsable. Captura del espacio SIPAD en Jira, 11 de diciembre de 2026.'))
A(('fig', 'jcrono', 'Cronograma de los cuatro Sprints en Jira', IMG + '/jira_cronograma.jpeg',
   'Vista Cronograma de Jira con las épicas y las historias de los Sprints 1 a 4. Captura del espacio SIPAD en Jira, 11 de diciembre de 2026.'))
A(('sub', 'Trabajo futuro: backlog del producto'))
A(('p', 'Lo que no forma parte del MVP queda en el backlog del producto con su historia en Jira y, en el caso de las historias, con su wireframe '
        'aprobado. La {T:futuro} ordena ese trabajo para una siguiente versión.'))
A(('tabla', 'futuro', 'Backlog del producto después del MVP', ['Referencia', 'Trabajo', 'Tipo'],
   FUTURO, [2000, 5272, 1800],
   'Fuente: backlog de Jira y matriz de calidad. Elaboración propia.'))
A(('sub', 'Cierre del Sprint 4 y del proyecto: revisión y retrospectiva'))
A(('p', 'El MVP de SIPAD se entrega con el ciclo completo funcionando en producción: del registro de la demanda y la generación de la propuesta, pasando por el '
        'ajuste manual y la revisión, hasta la aprobación, la publicación y la consulta del horario, con los cinco perfiles del sistema (Administración, '
        'Coordinación académica, Dirección de carrera, Docente y Estudiante). Las 15 historias del MVP están finalizadas en Jira con su prueba de QA en Render.'))
A(('p', 'Como la asignatura termina con este Sprint, no hay un Sprint siguiente. Lo que no forma parte del MVP queda registrado en el backlog del producto '
        '({T:futuro}) como mejora para una versión posterior, no como trabajo pendiente del curso.'))
A(('p', 'La revisión del incremento con la docente y el Product Owner es la presentación final del 12/12/2026, después de esta entrega: el equipo muestra '
        'el sistema funcionando en Render con un perfil por integrante.'))
A(('p', 'El 11/12/2026 el equipo ensayó la presentación con cronómetro y cerró el Sprint con la retrospectiva. Asistieron Edwin Baque, '
        'Alejandro Salgado, Cristian David Mejía y Paúl Morales; Wilson Muñoz, Steven Montenegro y Christian Cela no pudieron asistir y lo tratado se les compartió '
        'en el grupo del equipo. La minuta está en docs/sprint4/minutas.'))
A(('p', 'Qué salió bien: se vio el ciclo completo funcionando en producción (demanda académica, propuestas sin choques, ajuste manual, aprobación, publicación y '
        'consulta del horario) y cada paso quedó registrado en la bitácora, con el usuario y la fecha. El MVP se entrega con la suite automatizada sin fallos y con las '
        'pruebas integrales del flujo completo en Render, y lo que quedó fuera del MVP está en el backlog del producto. Qué se puede mejorar: el ensayo duró unos 17 minutos '
        'frente a los 14,5 previstos para la exposición, un tiempo que se mejora con la práctica.'))
A(('p', 'El Scrum Master llevó además estos hechos del Sprint, registrados en Jira y GitHub: el Sprint de siete días obligó a congelar el '
        'código antes de las pruebas finales; las decisiones del Product Owner por mensaje, registradas el mismo día en Jira, permitieron cerrar el alcance '
        'sin detener el trabajo; un cambio decidido a dos días del cierre (SIPAD-153) necesitó dos rondas de QA; y la revisión de QA de cada Pull Request '
        'evitó que llegaran defectos críticos a producción.'))
A(('p', 'El 11/12/2026 la docente calificó la entrega del Sprint 3 y dejó observaciones, que se atendieron así. BPM: pidió revisar si corresponde incluir '
        'correos, mensajes de notificación, eventos de espera y compuertas; el BPMN v2 de la sección 10.6 ya modela el envío de correos, la notificación y el rechazo '
        'que devuelve el horario a Borrador, y no se agregaron eventos de espera. Matriz de calidad: pidió metas medibles y alcanzables; las metas de historias '
        'terminadas, PR con revisión de QA y pruebas aprobadas pasaron a 0,90, 0,90 y 0,98 (CC-14). Control de cambios: pidió adjuntar evidencias; cada reporte cita '
        'sus fuentes en Jira y GitHub. Tareas en Backlog: el Product Owner confirmó el 11/12/2026 que HU15, HU17 a HU20 (SIPAD-38 a SIPAD-42) y la importación '
        'desde Excel (SIPAD-151) quedan fuera del MVP, y cada historia lo registra con un comentario en Jira.'))
