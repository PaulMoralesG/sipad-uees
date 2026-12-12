const fs = require('fs');
const D = require('docx');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
  AlignmentType, HeadingLevel, LevelFormat, ImageRun, PageBreak, TableOfContents, Footer, PageNumber,
  BorderStyle } = D;

const VINO = '7A1F3D', GRIS = 'F2F2F2', W = 9360;
const IMG = '/home/claude/';
const NUMS = [];

// ---------- helpers
const run = (t, o = {}) => new TextRun({ text: t, ...o });
function rich(t) { // **negrita**
  return t.split(/(\*\*[^*]+\*\*)/).filter(Boolean).map(s =>
    s.startsWith('**') ? run(s.slice(2, -2), { bold: true }) : run(s));
}
const p = (t, o = {}) => new Paragraph({ children: rich(t), spacing: { after: 120 }, ...o });
const HEADS = [];
const h1 = t => { HEADS.push([1, t]); return new Paragraph({ heading: HeadingLevel.HEADING_1, children: [run(t)] }); };
const h2 = t => { HEADS.push([2, t]); return new Paragraph({ heading: HeadingLevel.HEADING_2, children: [run(t)] }); };
const PAGES = fs.existsSync('/home/claude/manual/toc.json') ? JSON.parse(fs.readFileSync('/home/claude/manual/toc.json', 'utf8')) : {};
const TOCPH = [];
const li = t => new Paragraph({ numbering: { reference: 'vi', level: 0 }, children: rich(t), spacing: { after: 60 } });
let nlist = 0;
function pasos(arr) { // lista numerada que reinicia
  const ref = 'n' + (nlist++); NUMS.push(ref);
  return arr.map(t => new Paragraph({ numbering: { reference: ref, level: 0 }, children: rich(t), spacing: { after: 60 } }));
}
const pend = t => new Paragraph({ spacing: { after: 120 }, children: [run('[Por confirmar] ' + t, { highlight: 'yellow' })] });
const nota = t => new Paragraph({ spacing: { before: 60, after: 160 }, shading: { type: ShadingType.CLEAR, fill: 'FBF1F4' },
  border: { left: { style: BorderStyle.SINGLE, size: 18, color: VINO, space: 6 } }, children: rich('**Nota:** ' + t) });

const borde = { style: BorderStyle.SINGLE, size: 4, color: 'BFBFBF' };
const bordes = { top: borde, bottom: borde, left: borde, right: borde };
function cell(t, w, head = false) {
  return new TableCell({ width: { size: w, type: WidthType.DXA }, borders: bordes,
    shading: head ? { type: ShadingType.CLEAR, fill: VINO } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: String(t).split('\n').map(x => new Paragraph({ children: head ? [run(x, { bold: true, color: 'FFFFFF' })] : rich(x) })) });
}
function tabla(cols, rows) {
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: cols,
    rows: [new TableRow({ tableHeader: true, children: rows[0].map((t, i) => cell(t, cols[i], true)) }),
      ...rows.slice(1).map(r => new TableRow({ children: r.map((t, i) => cell(t, cols[i])) }))] });
}
let fig = 0;
function figura(file, pie) {
  fig++;
  return [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120 },
    children: [new ImageRun({ type: 'jpg', data: fs.readFileSync(IMG + file), transformation: { width: 590, height: 280 } })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [run(`Figura ${fig}. ${pie}`, { italics: true, size: 18 })] })];
}
function figpend(pie) {
  fig++;
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 200 },
    children: [run(`[Captura pendiente] Figura ${fig}. ${pie}`, { italics: true, size: 18, highlight: 'yellow' })] });
}
// ---------- contenido
const C = [];
const add = (...x) => x.flat().forEach(e => C.push(e));

// Portada
add(new Paragraph({ spacing: { before: 1800 }, alignment: AlignmentType.CENTER, children: [run('Universidad Espíritu Santo', { size: 28, color: VINO, bold: true })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 600 }, children: [run('Ingeniería de Software II · Equipo Scrum 3', { size: 22 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [run('Manual de usuario', { size: 52, bold: true, color: VINO })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 900 }, children: [run('Sistema de Planificación Académica y Asignación Docente (SIPAD)', { size: 26 })] }),
  tabla([2600, 6760], [
    ['Dato', 'Detalle'],
    ['Docente', 'Ing. Victoria de Lourdes García Velásquez'],
    ['Versión del sistema', 'MVP 1.0 – Sprint 4 (desplegado en Render)'],
    ['Dirección del sistema', 'https://sipad-r58s.onrender.com'],
    ['Elaborado por', 'Equipo Scrum 3'],
    ['Fecha', '11 de diciembre de 2026'],
  ]),
  new Paragraph({ children: [new PageBreak()] }),
  h1('Contenido'),
  { __toc: true },
  new Paragraph({ children: [new PageBreak()] }));

// 1
add(h1('1. Introducción'),
  p('Este manual explica cómo usar SIPAD, el sistema web que apoya a la universidad en la planificación del período académico: registra la oferta, la demanda de paralelos y la disponibilidad de los docentes, genera una propuesta de horario sin choques, permite ajustarla a mano y la lleva por un flujo de revisión, aprobación y publicación.'),
  p('Está escrito para las personas que usan el sistema, no para el equipo técnico. Cada capítulo corresponde a un perfil, así cada lector puede ir directo a la parte que le toca.'),
  h2('1.1 Perfiles del sistema'),
  tabla([2500, 6860], [
    ['Perfil', 'Qué hace en SIPAD'],
    ['Administrador', 'Crea las cuentas, asigna roles y tiene acceso a todas las opciones del sistema.'],
    ['Coordinador académico', 'Carga los catálogos, registra la demanda, genera y ajusta la propuesta de horario, la envía a aprobación y publica el horario aprobado.'],
    ['Director de carrera', 'Revisa los horarios de sus carreras asignadas y los aprueba o rechaza con una observación.'],
    ['Docente', 'Registra su disponibilidad y consulta su horario publicado.'],
    ['Estudiante', 'Consulta el horario publicado y lo descarga en PDF.'],
  ]),
  p(''),
  p('Una misma cuenta puede tener más de un rol; en ese caso el menú muestra la suma de las opciones de cada rol.'));

// 2
add(h1('2. Acceso al sistema'),
  h2('2.1 Requisitos'),
  li('Un navegador actualizado (Chrome, Edge, Firefox o Safari) en computadora, tableta o teléfono.'),
  li('Conexión a internet y una cuenta creada por el Administrador.'),
  nota('SIPAD está publicado en un plan gratuito de Render. Si nadie lo usó en los últimos minutos, la primera carga puede tardar alrededor de 40 segundos. Es normal: espere sin recargar la página.'),
  h2('2.2 Iniciar sesión'),
  ...pasos(['Abra **https://sipad-r58s.onrender.com** en el navegador.',
    'Escriba su **Usuario institucional** y su **Contraseña**.',
    'Pulse **Ingresar**. El sistema abre la pantalla de inicio.']),
  h2('2.3 Recuperar la contraseña'),
  ...pasos(['En la pantalla de inicio de sesión pulse **¿Olvidaste tu contraseña?**',
    'Escriba el correo registrado en su cuenta y pulse **Enviar enlace**.',
    'Abra el correo que recibe y siga el enlace. Escriba la nueva contraseña y pulse **Guardar contraseña**.',
    'Vuelva al inicio de sesión e ingrese con la nueva contraseña.']),
  p('Si el enlace caducó, use **Pedir otro enlace**. El correo lo envía el servicio de correo del sistema (Brevo); si no aparece, revise la carpeta de correo no deseado.'),
  h2('2.4 Pantalla de inicio y menú'),
  p('Al ingresar verá un saludo con su nombre y los roles de su cuenta. A la izquierda está el menú lateral con las opciones de su perfil; en el teléfono el menú se abre con el botón **☰**. Si su cuenta todavía no tiene un rol, el sistema lo indica y debe pedir al Administrador que se lo asigne.'),
  ...figura('i4_render_inicio.jpeg', 'Pantalla de inicio con el menú lateral.'),
  p('Para salir pulse **Cerrar sesión**. Para usuarios de teclado o lector de pantalla, el enlace **Saltar al contenido** lleva directo a la parte principal de cada página.'),
  h2('2.5 Opciones del menú por perfil'),
  tabla([2760, 1320, 1320, 1320, 1320, 1320], [
    ['Opción', 'Admin.', 'Coord.', 'Director', 'Docente', 'Estud.'],
    ['Inicio', 'Sí', 'Sí', 'Sí', 'Sí', 'Sí'],
    ['Estructura institucional', 'Sí', 'Sí', '–', '–', '–'],
    ['Planes y cursos', 'Sí', 'Sí', '–', '–', '–'],
    ['Período y jornadas', 'Sí', 'Sí', '–', '–', '–'],
    ['Docentes', 'Sí', 'Sí', '–', '–', '–'],
    ['Disponibilidad', '*', '*', '*', 'Sí', '–'],
    ['Recursos', 'Sí', 'Sí', '–', '–', '–'],
    ['Demanda', 'Sí', 'Sí', 'Sí', '–', '–'],
    ['Horarios', 'Sí', 'Sí', 'Sí', '–', '–'],
    ['Reglas de asignación', 'Sí', 'Sí', 'Consulta', '–', '–'],
    ['Por aprobar', 'Sí', 'Sí', 'Sí', '–', '–'],
    ['Mi horario', 'Sí', 'Sí', '–', 'Sí', 'Sí'],
    ['Usuarios y roles', 'Sí', '–', '–', '–', '–'],
  ]),
  p('* Disponibilidad aparece solo si la cuenta tiene el rol Docente y su correo coincide con el de una ficha de docente.'),
  nota('Limitación conocida del MVP: el Director de carrera puede ver la demanda y generar propuestas de horario de carreras que no tiene asignadas. La aprobación y el rechazo sí se limitan a sus carreras asignadas. El Product Owner decidió el 09/12/2026 dejarlo así en esta versión (SIPAD-154).'));

// 3
add(h1('3. Flujo general del horario'),
  p('El horario de una carrera pasa por estos estados. Cada paso lo hace un perfil distinto, así nadie aprueba su propio trabajo.'),
  tabla([1900, 2600, 4860], [
    ['Estado', 'Quién actúa', 'Qué significa'],
    ['Borrador', 'Coordinación académica', 'Propuesta generada o en ajuste. Se puede mover bloques y corregir choques.'],
    ['En revisión', 'Director de carrera', 'Enviada a aprobación. El director la revisa y decide.'],
    ['Rechazado', 'Coordinación académica', 'El director la devolvió con una observación. Se corrige y se vuelve a enviar.'],
    ['Aprobado', 'Coordinación académica', 'El director la aprobó. Falta publicarla.'],
    ['Publicado', 'Docentes y estudiantes', 'Horario vigente. Se consulta en Mi horario y se descarga en PDF.'],
  ]),
  p(''),
  p('Si un horario publicado necesita cambios, la Coordinación usa **Crear nueva versión**: se crea una copia en Borrador y la versión publicada sigue vigente hasta que la nueva se publique.'),
  p('Orden de trabajo recomendado para un período: catálogos → período y jornadas → docentes y disponibilidad → recursos → demanda → reglas → generar propuesta → ajuste → enviar a aprobación → aprobar → publicar.'));

// 4 Admin
add(h1('4. Perfil Administrador'),
  p('El Administrador tiene todas las opciones de la Coordinación académica (capítulo 5) y, además, la administración de cuentas.'),
  h2('4.1 Crear un usuario'),
  ...pasos(['En el menú abra **Usuarios y roles** y pulse **+ Nuevo usuario**.',
    'Complete los datos de la cuenta: usuario, nombres, correo y contraseña inicial.',
    'Pulse **Guardar**.']),
  nota('Para que un docente vea la opción Disponibilidad, el correo de su cuenta debe ser el mismo que el de su ficha en **Docentes**.'),
  h2('4.2 Asignar roles'),
  ...pasos(['En **Usuarios y roles** ubique la cuenta y pulse **Roles**.',
    'Marque uno o varios roles: Administrador, Coordinador académico, Director de carrera, Docente o Estudiante.',
    'Pulse **Guardar**. El menú de esa persona cambia en su próximo ingreso a cada página.']),
  h2('4.3 Asignar carreras a un Director de carrera'),
  p('Un Director de carrera solo ve y decide, en Por aprobar, los horarios de las carreras que tiene asignadas; sin ninguna asignada no ve horarios para aprobar. La asignación se hace en el panel de administración:'),
  ...pasos(['Ingrese a **https://sipad-r58s.onrender.com/admin/** con la cuenta de Administrador.',
    'Abra **Carreras asignadas** y pulse **Añadir**.',
    'Elija el usuario y la carrera, y guarde. Repita por cada carrera que dirija.']),
  h2('4.4 Editar o desactivar una cuenta'),
  p('En **Usuarios y roles** use **Editar** para corregir datos o **Desactivar** para impedir el ingreso sin borrar el historial. Se recomienda desactivar en lugar de eliminar, porque las acciones de la cuenta quedan en la auditoría.'),
  h2('4.5 Alta de estudiantes'),
  p('Una cuenta con rol Estudiante debe tener una carrera y un nivel para ver su horario. Solo el Administrador la registra:'),
  ...pasos(['Cree la cuenta en **Usuarios y roles** con el rol **Estudiante** (ver 4.1).',
    'En la lista de usuarios pulse **Ficha** junto a esa cuenta.',
    'Elija la **carrera** y el **nivel** y pulse **Guardar**. El sistema rechaza un nivel que no exista en los planes de estudio de esa carrera.',
    'Para cambiar o quitar la ficha, vuelva a pulsar **Ficha**. Cada alta, cambio o baja queda en la auditoría.']),
  nota('Un estudiante sin ficha no ve ningún horario: la pantalla le avisa que su cuenta no tiene carrera y nivel asignados.'));

// 5 Coordinador
add(h1('5. Perfil Coordinador académico'),
  h2('5.1 Estructura institucional'),
  p('En **Estructura institucional** se registran, en este orden, los **Campus**, las **Facultades** y las **Carreras**. Cada pestaña tiene su botón (**+ Nuevo campus**, **+ Nueva facultad**, **+ Nueva carrera**) y, en cada fila, **Editar** y **Eliminar**. El sistema no deja eliminar un registro que otros datos están usando.'),
  h2('5.2 Planes y cursos'),
  p('En **Planes y cursos** cree el plan de estudios de cada carrera con **+ Nuevo plan** y agregue sus cursos con **+ Nuevo curso** (nivel, horas y tipo de aula que necesita). Desde el detalle del plan puede **Asociar curso**.'),
  h2('5.3 Período y jornadas'),
  ...pasos(['En **Período y jornadas** pulse **Nuevo período** e indique el código, la fecha de inicio y de fin, la **fecha límite de disponibilidad** y el estado.',
    'Cree las jornadas con **Nueva jornada** (por ejemplo, matutina o nocturna).',
    'Dentro de cada jornada agregue sus franjas horarias con **Agregar franja** (día, hora de inicio y hora de fin).']),
  nota('La fecha límite de disponibilidad define hasta cuándo los docentes pueden marcar sus franjas. Después de esa fecha el registro aparece cerrado.'),
  h2('5.4 Docentes'),
  p('En **Docentes** pulse **+ Nuevo docente** y registre sus datos, el correo institucional, la carga máxima y el valor hora del período. Con **Campus** indique en qué sedes puede dictar clases.'),
  h2('5.5 Recursos'),
  p('En **Recursos** registre las aulas y laboratorios con **+ Nuevo recurso**: nombre, campus, capacidad y tipo de uso. Si falta un tipo, créelo con **Nuevo tipo de uso**. El motor solo asigna un curso a un aula con capacidad y tipo de uso compatibles.'),
  h2('5.6 Demanda'),
  ...pasos(['En **Demanda** pulse **+ Registrar demanda**.',
    'Elija el período, la carrera, el curso y el número de estudiantes esperados.',
    'Pulse **Guardar**. El sistema crea o actualiza solo los paralelos (P01, P02…) según el cupo.']),
  h2('5.7 Reglas de asignación'),
  p('En **Reglas de asignación** se configuran los límites que usa el motor (por ejemplo, horas máximas por docente). Una regla puede ser general, de una carrera, de un período o de una carrera y período; la más específica tiene prioridad. Use **Crear regla de asignación**, **Editar** o **Activar/Desactivar** en la tabla **Reglas configuradas**.'),
  h2('5.8 Generar la propuesta de horario'),
  ...pasos(['Abra **Horarios**, elija el **período** y la **carrera** y, si desea, escriba una observación.',
    'Pulse **Generar propuesta**. El horario se crea en estado **Borrador**.',
    'Revise el **Resultado de la asignación**: bloques creados y, si los hay, los **paralelos no asignados y su causa** (por ejemplo, sin docente disponible o sin aula de la capacidad necesaria).',
    'Use **Ver en calendario** para ver la semana completa.']),
  p('La propuesta respeta la disponibilidad docente, la capacidad y el tipo de aula, y los horarios ya aprobados o publicados de otras carreras.'),
  h2('5.9 Ajuste manual'),
  ...pasos(['Desde la propuesta pulse **Ajustar horario**.',
    'Arrastre un bloque a otro día u hora, o use **Mover** y elija el destino en la ventana.',
    'El sistema prueba el cambio antes de aplicarlo: los bloques en rojo tienen choque y los verdes fueron movidos.',
    'Si se equivoca, pulse **Deshacer último cambio**.',
    'Cuando termine, pulse **Guardar horario**.']),
  ...figura('i4_render_ajuste.jpeg', 'Ajuste manual del horario.'),
  h2('5.10 Enviar a aprobación'),
  p('Con el horario sin choques pulse **Enviar a aprobación**. El horario pasa a **En revisión** y queda en la bandeja del Director de carrera. Si todavía hay choques de docente, aula o paralelo, el botón no se habilita y el sistema indica cuántos faltan corregir.'),
  h2('5.11 Publicar y crear una nueva versión'),
  p('Cuando el director aprueba, el horario pasa a **Aprobado**. En **Por aprobar** abra el detalle y pulse **Publicar**: el horario queda **Publicado** y visible en **Mi horario**. Si luego necesita un cambio, use **Crear nueva versión**.'),
  h2('5.12 Mi horario'),
  p('La Coordinación también puede consultar los horarios publicados en **Mi horario**, filtrar por carrera, nivel, paralelo o docente y descargarlos con **Descargar PDF** (ver 7.2).'));

// 6 Director
add(h1('6. Perfil Director de carrera'),
  p('El Director de carrera ve los horarios de las carreras que tiene asignadas (ver 4.3) y decide si se aprueban.'),
  h2('6.1 Revisar un horario'),
  ...pasos(['Abra **Por aprobar**. Verá los horarios de sus carreras que están **En revisión** o **Aprobados**.',
    'Pulse **Revisar** o **Ver detalle**. La pantalla muestra quién lo envió y cuándo, el calendario de la semana y si hay choques de docente, aula o paralelo.']),
  nota('Si la bandeja está vacía, es porque la Coordinación todavía no ha enviado ningún horario de sus carreras. No es un error.'),
  ...figura('i4_render_aprobacion.jpeg', 'Detalle de un horario por aprobar.'),
  h2('6.2 Aprobar'),
  p('Pulse **Aprobar** y confirme. El horario pasa a **Aprobado** y la Coordinación ya puede publicarlo.'),
  h2('6.3 Rechazar'),
  ...pasos(['Pulse **Rechazar**.',
    'Escriba la **observación del rechazo**. Es obligatoria: explique qué se debe corregir.',
    'Pulse **Confirmar rechazo**. El horario vuelve a la Coordinación con su observación.']),
  h2('6.4 Consultas'),
  p('El director también puede consultar la **Demanda**, los **Horarios** y las **Reglas de asignación** (solo lectura).'));

// 7 Docente
add(h1('7. Perfil Docente'),
  h2('7.1 Registrar la disponibilidad'),
  ...pasos(['Abra **Disponibilidad**. Verá el período y la fecha límite para registrar.',
    'Indique su **carga máxima semanal (horas)**.',
    'Marque en la grilla las franjas en las que puede dictar clases. El contador **Horas marcadas** se actualiza solo.',
    'Si necesita un horario distinto a las franjas de la grilla, use **Registrar franja individual**.',
    'Pulse **Guardar disponibilidad**.']),
  p('Pasada la fecha límite el registro aparece **cerrado** y solo se puede consultar. Si necesita un cambio, comuníquese con la Coordinación académica.'),
  h2('7.2 Consultar Mi horario'),
  ...pasos(['Abra **Mi horario**. Se muestra el horario publicado del período con su versión.',
    'Use los filtros para ver por nivel, paralelo o docente.',
    'Pulse **Descargar PDF**: el archivo se descarga directamente con los filtros que tenga aplicados.']),
  p('Si todavía no hay un horario publicado, la pantalla lo indica. Aparecerá cuando el director lo apruebe y la Coordinación lo publique.'),
  ...figura('i4_render_mi_horario.jpeg', 'Consulta de Mi horario.'));

// 8 Estudiante
add(h1('8. Perfil Estudiante'),
  p('El estudiante consulta el horario publicado en **Mi horario** y lo descarga en PDF, con los mismos pasos de la sección 7.2.'),
  p('Por decisión del Product Owner (08/12/2026), el estudiante ve solo el horario de **su carrera y su nivel**, que fija el Administrador en su ficha (sección 4.5). La carrera y el nivel aparecen fijos, sin selectores; puede filtrar por paralelo, docente y aula dentro de su nivel. Si cambia la carrera o el nivel en la dirección de la página, el cambio se ignora. El PDF aplica la misma restricción.'),
  p('La restricción se mantiene si la cuenta también tiene el rol Docente: ve su carrera y su nivel según la ficha. Una cuenta que solo tiene el rol Docente consulta el horario publicado como se explica en la sección 7.2.'));

// 9 problemas
add(h1('9. Mensajes frecuentes y solución de problemas'),
  tabla([3300, 6060], [
    ['Situación', 'Qué hacer'],
    ['La página tarda en abrir', 'Espere unos 40 segundos; el servidor gratuito se está activando.'],
    ['“Tu cuenta aún no tiene módulos habilitados”', 'Pida al Administrador que le asigne un rol.'],
    ['No aparece la opción Disponibilidad', 'El correo de su cuenta debe coincidir con el de su ficha de docente. Avise al Administrador.'],
    ['“Registro cerrado” en Disponibilidad', 'Pasó la fecha límite del período. Coordine el cambio con la Coordinación académica.'],
    ['Paralelos no asignados al generar', 'Revise la causa indicada: falta de disponibilidad docente, de aulas con capacidad o tipo de uso, o reglas muy restrictivas. Corrija y genere de nuevo.'],
    ['“Hay N choques. Corrígelos antes de enviar a aprobación”', 'Use Ajustar horario y mueva los bloques marcados en rojo.'],
    ['“Este horario es de una carrera que no tienes asignada”', 'El Director solo ve sus carreras. El Administrador debe asignarle la carrera.'],
    ['Mi horario dice que no hay horario publicado', 'El horario aún no se aprueba o no se publica.'],
    ['No llega el correo para recuperar la contraseña', 'Revise el correo no deseado y use “Pedir otro enlace”.'],
  ]));

// 10 glosario
add(h1('10. Glosario'),
  tabla([2600, 6760], [
    ['Término', 'Significado'],
    ['Período', 'Ciclo académico para el que se planifica el horario.'],
    ['Jornada y franja', 'Bloque del día (matutino, nocturno…) y sus intervalos de clase por día y hora.'],
    ['Demanda', 'Número de estudiantes esperados por curso; de ahí salen los paralelos.'],
    ['Paralelo', 'Grupo de un curso (P01, P02…).'],
    ['Choque', 'Un docente, un aula o un paralelo con dos clases a la misma hora.'],
    ['Propuesta', 'Horario generado automáticamente por el sistema, en Borrador.'],
    ['Versión', 'Cada horario publicado tiene un número de versión; una nueva versión no borra la anterior hasta publicarse.'],
  ]),
  h1('Control de versiones del manual'),
  tabla([1500, 1900, 5960], [
    ['Versión', 'Fecha', 'Cambio'],
    ['0.9', '08/12/2026', 'Borrador con los cinco perfiles; quedan marcados los puntos por confirmar.'],
    ['1.0', '11/12/2026', 'Versión final: se confirman la ficha y la consulta del estudiante y la descarga directa del PDF, según las pruebas de QA en Render del 08 al 11/12/2026.'],
  ]));

// índice estático con las páginas del render anterior
const idx = C.findIndex(e => e && e.__toc);
const tocParas = HEADS.filter(([l, t]) => t !== 'Contenido').map(([l, t]) => new Paragraph({
  tabStops: [{ type: D.TabStopType.RIGHT, position: 9350, leader: D.LeaderType.DOT }],
  indent: { left: l === 2 ? 400 : 0 }, spacing: { after: 60 },
  children: [run(t, { bold: l === 1 }), new TextRun({ text: '\t' + (PAGES[t] || ''), size: 22 })] }));
C.splice(idx, 1, ...tocParas);
fs.writeFileSync('/home/claude/manual/heads.json', JSON.stringify(HEADS.map(h => h[1])));
const doc = new Document({
  creator: 'Equipo Scrum 3', title: 'Manual de usuario SIPAD',
  styles: {
    default: { document: { run: { font: 'Calibri', size: 22 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: 'Calibri', size: 32, bold: true, color: VINO }, paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: 'Calibri', size: 26, bold: true, color: '333333' }, paragraph: { spacing: { before: 240, after: 100 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: 'vi', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ...NUMS.map(r => ({ reference: r, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] })),
  ] },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [run('Manual de usuario SIPAD · Página ', { size: 18, color: '777777' }), new TextRun({ children: [PageNumber.CURRENT], size: 18, color: '777777' })] })] }) },
    children: C,
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync('/home/claude/manual/Manual_de_Usuario_SIPAD.docx', b); console.log('ok'); });
