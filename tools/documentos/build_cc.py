#!/usr/bin/env python3
"""Control de cambios: registro al 07/12/2026 y reportes CC-08 a CC-11."""
import re, shutil
from xml.sax.saxutils import escape
SRC, OUT = '/tmp/dv5/cc_un', '/tmp/dv5/cc4'
shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(SRC, OUT)
DOC = f'{OUT}/word/document.xml'
x = open(DOC, encoding='utf-8').read()

def rep(a, b, count=1):
    global x
    assert a in x, a
    x = x.replace(a, b, count)

def set_cell_text(tc, text):
    """Deja el texto de la celda en un solo run (conserva el formato del primer run con texto)."""
    paras = re.findall(r'<w:p[ >].*?</w:p>', tc, re.S)
    p0 = paras[0]
    m = re.search(r'<w:r>(?:(?!</w:r>).)*?<w:t[^>]*>.*?</w:t></w:r>', p0, re.S)
    rpr = re.search(r'<w:rPr>.*?</w:rPr>', m.group(0), re.S) if m else None
    rpr = rpr.group(0) if rpr else ''
    ppr = re.search(r'<w:pPr>.*?</w:pPr>', p0, re.S)
    ppr = ppr.group(0) if ppr else ''
    newp = f'<w:p>{ppr}<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
    start = tc.index(paras[0]); end = tc.index(paras[-1]) + len(paras[-1])
    return tc[:start] + newp + tc[end:]

def set_row(tbl, label, value, idx=-1):
    """En la fila que contiene `label`, reemplaza el texto de la celda idx."""
    rows = re.findall(r'<w:tr[ >].*?</w:tr>', tbl, re.S)
    for r in rows:
        if label in ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', r)):
            tcs = re.findall(r'<w:tc>.*?</w:tc>', r, re.S)
            nr = r.replace(tcs[idx], set_cell_text(tcs[idx], value), 1)
            return tbl.replace(r, nr, 1)
    raise SystemExit('no hay fila ' + label)

def decision(tbl, texto):
    rows = re.findall(r'<w:tr[ >].*?</w:tr>', tbl, re.S)
    r = [r for r in rows if '>ACEPTADO<' in r][0]
    tc = re.findall(r'<w:tc>.*?</w:tc>', r, re.S)[0]
    p = re.findall(r'<w:p[ >].*?</w:p>', tc, re.S)[0]
    ppr = re.search(r'<w:pPr>.*?</w:pPr>', p, re.S).group(0)
    rpr = re.search(r'<w:r><w:rPr>(.*?)</w:rPr><w:t>ACEPTADO', p, re.S)
    rpr = re.sub(r'<w:b/>|<w:b w:val="true"/>', '', rpr.group(1)) if rpr else ''
    add = f'<w:p>{ppr}<w:r></w:r></w:p><w:p>{ppr}<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(texto)}</w:t></w:r></w:p>'
    ntc = tc.replace('</w:tc>', add + '</w:tc>')
    return tbl.replace(r, r.replace(tc, ntc, 1), 1)

# ---------------- registro
rep('hasta el corte del Sprint 3.', 'hasta el corte del Sprint 4 (11/12/2026).')
rep('Registro de cambios al 01/12/2026', 'Registro de cambios al 11/12/2026')
tbls = list(re.finditer(r'<w:tbl>.*?</w:tbl>', x, re.S))
reg = [t for t in tbls if 'CC-06' in t.group(0) and 'Seguimiento en Jira' in t.group(0)][0]
rt = reg.group(0)
rows = re.findall(r'<w:tr[ >].*?</w:tr>', rt, re.S)
r07 = [r for r in rows if '>CC-07<' in r][0]
tcs = re.findall(r'<w:tc>.*?</w:tc>', r07, re.S)
n07 = r07
for i, v in ((1, '01/12 y 07/12/2026'), (2, 'Importación de la demanda desde Excel (HU09): pasa al backlog; el MVP usa el registro manual'),
             (3, 'Aceptado (07/12)'), (4, 'SIPAD-31, SIPAD-103, SIPAD-151')):
    n07 = n07.replace(tcs[i], set_cell_text(tcs[i], v), 1)
NUEVOS = [('CC-08', '07/12/2026', 'El ajuste manual (HU12) bloquea los movimientos fuera de la disponibilidad del docente', 'Aceptado', 'SIPAD-34, SIPAD-124, PR #127'),
          ('CC-09', '07/12/2026', 'La consulta del horario (HU14) incluye a docentes y estudiantes, con descarga en PDF', 'Aceptado', 'SIPAD-37, SIPAD-130, PR #119 y #133'),
          ('CC-10', '07/12/2026', 'HU15, HU17, HU18 y HU20 fuera del MVP; HU19 como consulta por Administración', 'Aceptado', 'SIPAD-38 a SIPAD-42'),
          ('CC-11', '05/12 y 07/12/2026', 'Mejoras de UX de la clase del 05/12 (SIPAD-147 a 149) y su asignación por rol', 'Aceptado', 'SIPAD-147, 148, 149; PR #128, #129, #130'),
          ('CC-12', '08/12 y 09/12/2026', 'El estudiante solo consulta el horario de su carrera y nivel, según su ficha, también si tiene el rol Docente', 'Aceptado e implementado (10/12)', 'SIPAD-37, SIPAD-153; PR #134 y #137'),
          ('CC-13', '09/12/2026', 'Dirección conserva la consulta de la demanda y la generación de propuestas de otras carreras (límite conocido)', 'Aceptado sin cambio de código', 'SIPAD-154'),
          ('CC-14', '11/12/2026', 'Metas de la matriz de calidad ajustadas por pedido de la docente (medibles y alcanzables); el resultado del Sprint 4 no cambia', 'Aplicado (11/12)', 'Metricas_de_Calidad_SIPAD.xlsx y Documento Visión')]
extra = ''
for vals in NUEVOS:
    nr = r07
    for tc, v in zip(tcs, vals):
        nr = nr.replace(tc, set_cell_text(tc, v), 1)
    extra += nr
rt2 = rt.replace(r07, n07 + extra, 1)
x = x.replace(rt, rt2, 1)

# ---------------- reporte CC-07 (decisión)
rep('Importación de la demanda desde Excel (HU09) en evaluación para el Sprint 4', 'Importación de la demanda desde Excel (HU09): pasa al backlog del producto')
tbls = list(re.finditer(r'<w:tbl>.*?</w:tbl>', x, re.S))
t07m = [t for t in tbls if 'CÓDIGO CC-07' in t.group(0)][0]
t07 = t07m.group(0)
n = set_row(t07, 'OTROS IMPACTOS', 'El 02/12 la historia pasó al Sprint 4; el 07/12 el PO decidió presentar el MVP con el registro manual y llevar la importación al backlog (SIPAD-151). SIPAD-31 se cierra con la aceptación del alcance ajustado.')
n = decision(n, 'Aceptado por el PO el 07/12/2026: la importación pasa al backlog (SIPAD-151) y la prueba RG-02 queda para esa versión.')
x = x.replace(t07, n, 1)

# ---------------- reportes nuevos: se copia el bloque del CC-07 (título, tabla y nota)
tbls = list(re.finditer(r'<w:tbl>.*?</w:tbl>', x, re.S))
t07m = [t for t in tbls if 'CÓDIGO CC-07' in t.group(0)][0]
paras_before = list(re.finditer(r'<w:p[ >](?:(?!<w:p[ >]).)*?</w:p>', x[:t07m.start()], re.S))
cap_start = paras_before[-2].start()          # «Tabla N» y título
note = re.search(r'<w:p[ >].*?</w:p>', x[t07m.end():], re.S)
blk_end = t07m.end() + note.end()
BLK = x[cap_start:blk_end]
# plantilla limpia: reporte sin la decisión del CC-07
tpl_tbl = re.search(r'<w:tbl>.*?</w:tbl>', BLK, re.S).group(0)
REP = [
 dict(c='CC-08', t='Bloqueo del ajuste manual fuera de la disponibilidad docente', f='07/12/2026', req='SIPAD-34 (HU12)',
      sol='Alejandro Salgado Gaspar (QA y arquitectura)',
      des='Definir qué hace el ajuste manual cuando un movimiento deja la clase fuera de la disponibilidad registrada del docente. Propuesta: bloquear el movimiento, mostrar un aviso y conservar la posición original.',
      jus='En la prueba de QA en Render, la vista previa permitió mover una clase al viernes de 14:00 a 16:00 con disponibilidad del docente de 07:00 a 13:00 (SIPAD-124).',
      pre='USD 0.', tie='Se resolvió el mismo día con el PR #127, sin mover la fecha del 08/12.',
      tec='Validación en la vista previa y al guardar; si la disponibilidad cambia antes de guardar, se revierte todo el lote sin registrar auditoría.',
      otr='No se contempla la gestión de excepciones dentro del MVP.',
      dec='Aprobado por el PO en Jira el 07/12/2026. QA lo verificó en local y en Render; integrado con el PR #127 (merge e410146).',
      nota='Fuente: SIPAD-34, SIPAD-124, SIPAD-125 y PR #127. Elaboración propia.'),
 dict(c='CC-09', t='Consulta del horario para docentes y estudiantes, con descarga en PDF', f='07/12/2026', req='SIPAD-37 (HU14)',
      sol='Paúl Andrés Morales García (Scrum Master)',
      des='Definir el alcance de la consulta del horario publicado para el perfil de estudiante y el formato de la descarga.',
      jus='La historia nombraba al docente, pero el Acta de Constitución compromete la consulta por docentes y estudiantes desde la computadora o el celular, con impresión o PDF.',
      pre='USD 0.', tie='Sin impacto: la pantalla del PR #119 reutiliza la consulta del publicado (SIPAD-129).',
      tec='Acceso a Mi horario para Docente, Estudiante y Coordinación, con filtros y vista de impresión para guardar el PDF.',
      otr='Se mantienen los criterios de aceptación de filtros y compatibilidad móvil.',
      dec='Aprobado por el PO en Jira el 07/12/2026; el PDF actual se acepta. Integrado con el PR #119 y verificado en Render el 07/12.',
      nota='Fuente: SIPAD-37, SIPAD-130, SIPAD-131 y PR #119. Elaboración propia.'),
 dict(c='CC-10', t='Historias secundarias fuera del MVP y bitácora por Administración', f='07/12/2026', req='SIPAD-38 a SIPAD-42 (HU15, HU17 a HU20)',
      sol='Paúl Andrés Morales García (Scrum Master)',
      des='Confirmar que HU15, HU17, HU18 y HU20 quedan fuera del MVP y definir el alcance de HU19 (consultar la bitácora de auditoría).',
      jus='Son historias secundarias sin fecha desde el 18/11 (CC-02); el Sprint 4 se dedica a cerrar y probar el flujo principal del horario.',
      pre='USD 0.', tie='Libera el Sprint 4 para HU12, HU13, HU14 y las pruebas integrales.',
      tec='HU19: la bitácora ya registra el envío, la aprobación y la publicación, y Administración la consulta sin una pantalla propia.',
      otr='Las historias quedan en el backlog del producto con su wireframe aprobado.',
      dec='Aprobado por el PO el 07/12/2026, con constancia en SIPAD-38 a SIPAD-42.',
      nota='Fuente: SIPAD-38 a SIPAD-42 y minuta de arranque del Sprint 4. Elaboración propia.'),
 dict(c='CC-11', t='Mejoras de UX del Sprint 4 y su asignación por rol', f='05/12 y 07/12/2026', req='SIPAD-147, SIPAD-148 y SIPAD-149',
      sol='Paúl Andrés Morales García (Scrum Master)',
      des='Agregar al Sprint 4 tres mejoras halladas al revisar SIPAD en Render después de la clase de UX del 05/12 (confirmación en las acciones que cambian datos, accesibilidad base y datos de demostración con estado vacío) y asignarlas por rol.',
      jus='Mejoran la experiencia de uso y la demostración final. El 07/12 se asignaron a quien tenía capacidad en el mismo rol (frontend: Cristian David Mejía; backend: Christian Cela) para cumplir el 08/12.',
      pre='USD 0: se usa la capacidad del mismo rol.', tie='Plazo 08/12, antes de las pruebas integrales del 09/12.',
      tec='Cambios de interfaz y un comando de carga de datos DEMO que solo actúa en períodos DEMO.',
      otr='Sin impacto en otras historias.',
      dec='Aceptado. QA aprobó los PR #128, #129 y #130, integrados el 07/12/2026.',
      nota='Fuente: SIPAD-147, SIPAD-148, SIPAD-149 y minuta de arranque del Sprint 4. Elaboración propia.'),
 dict(c='CC-12', t='Consulta del horario del estudiante limitada a su carrera y nivel', f='08/12 y 09/12/2026', req='SIPAD-37 (HU14), SIPAD-153',
      sol='Edwin Xavier Baque Gutiérrez (Product Owner)',
      des='Limitar Mi horario, el PDF y la API del estudiante al horario publicado de su carrera y nivel, registrados en una ficha de estudiante. El 09/12 se precisó que una cuenta con los roles Estudiante y Docente también queda limitada; la cuenta solo Docente conserva su consulta.',
      jus='Con la consulta abierta, cualquier estudiante veía los horarios de todas las carreras. El PO prefirió la restricción antes que aceptar la consulta abierta (08/12).',
      pre='USD 0.', tie='Se implementó entre el 09/12 y el 10/12, antes del congelamiento del código del 10/12 a las 12:00.',
      tec='Ficha de estudiante con carrera y nivel (migración seguridad.0004), filtro en pantalla, PDF y API, y aviso cuando la cuenta no tiene ficha.',
      otr='La guía de usuario incluye el alta de la ficha del estudiante por Administración.',
      dec='Aprobado por el PO el 08/12 y precisado el 09/12/2026. QA lo aprobó en local y en Render (despliegue 18d4aa2, 10/12); integrado con los PR #137 y #134.',
      nota='Fuente: SIPAD-37, SIPAD-153 y PR #134 y #137. Elaboración propia.'),
 dict(c='CC-13', t='Alcance de Dirección en la demanda y la generación', f='09/12/2026', req='SIPAD-154',
      sol='Alejandro Salgado Gaspar (QA y arquitectura)',
      des='En las pruebas, Dirección pudo consultar la demanda y generar propuestas de carreras que no tiene asignadas. Se pidió decidir si se limita o se conserva.',
      jus='Aprobar y rechazar ya están limitados a sus carreras (403 fuera de su alcance); limitar también la consulta y la generación requería cambios de código cerca del congelamiento.',
      pre='USD 0.', tie='Sin impacto: no se cambia el código.',
      tec='Se conserva el comportamiento; queda como límite conocido del MVP.',
      otr='Se declara en la guía de usuario y en los documentos finales, y queda como mejora en el backlog.',
      dec='Aceptado por el PO el 09/12/2026 («dejemos como está»): límite conocido del MVP, sin cambio de código.',
      nota='Fuente: SIPAD-154. Elaboración propia.'),
 dict(c='CC-14', t='Metas medibles y alcanzables en la matriz de calidad', f='11/12/2026', req='Observación de la docente a la entrega anterior',
      sol='Docente de la asignatura (observación a la entrega anterior), registrada por Paúl Andrés Morales García (Scrum Master)',
      des='La docente indicó que la meta de 100 % no es recomendable y pidió hacerla medible y alcanzable. Se ajustó la meta de tres métricas: historias terminadas, 0,90; PR con revisión de QA, 0,90; pruebas aprobadas, 0,98. Se precisó cómo se mide cada una y se agregaron los umbrales de cumple, parcial y no cumple.',
      jus='Una meta de 1,00 deja sin margen a la medición y no distingue un incumplimiento real de una variación normal. En pruebas se fija 0,98 y no 0,95 porque, con 350 casos, 0,95 aceptaría 17 fallos.',
      pre='USD 0.', tie='Sin impacto en el cronograma.',
      tec='Cambia el valor de la meta y la fórmula en Metricas_de_Calidad_SIPAD.xlsx y en el Documento Visión; los resultados medidos no cambian. El PR con revisión de QA del Sprint 4 sigue en 0,75: queda en parcial y no alcanza la meta de 0,90 (#127, #132 y #133 son del QA y #123 es solo documentación); la fórmula no se modificó para igualar el resultado.',
      otr='Las evidencias de este y de los demás cambios (comentarios del Product Owner en Jira, Pull Requests y commits) se citan en el campo Fuente de cada reporte y pueden consultarse en Jira y en GitHub.',
      dec='Metas definidas por el QA (Alejandro Salgado) el 11/12/2026 a partir de la observación de la docente.',
      nota='Fuente: observación de la docente a la entrega anterior y Metricas_de_Calidad_SIPAD.xlsx. Elaboración propia.'),
]
tabn = int(re.search(r'Tabla (\d+)', BLK).group(1))
add = ''
for k, d in enumerate(REP):
    b = BLK.replace(f'Tabla {tabn}', f'Tabla {tabn + 1 + k}', 1)
    b = re.sub(r'Reporte de control de cambios CC-07:[^<]*', escape(f"Reporte de control de cambios {d['c']}: {d['t']}"), b, count=1)
    t = re.search(r'<w:tbl>.*?</w:tbl>', b, re.S).group(0)
    t2 = t.replace('CÓDIGO CC-07', f"CÓDIGO {d['c']}")
    t2 = set_row(t2, 'FECHA:', d['f'], 1); t2 = set_row(t2, 'FECHA:', d['req'], 3)
    for lab, key in (('NOMBRE DEL SOLICITANTE', 'sol'), ('DESCRIPCIÓN:', 'des'), ('JUSTIFICACIÓN:', 'jus'), ('IMPACTO EN EL PRESUPUESTO', 'pre'),
                     ('IMPACTO EN EL TIEMPO', 'tie'), ('IMPACTO TÉCNICO', 'tec'), ('OTROS IMPACTOS', 'otr')):
        t2 = set_row(t2, lab, d[key])
    # quitar la decisión del CC-07 que vino en la copia y poner la propia
    rows = re.findall(r'<w:tr[ >].*?</w:tr>', t2, re.S)
    r = [r for r in rows if '>ACEPTADO<' in r][0]
    tc = re.findall(r'<w:tc>.*?</w:tc>', r, re.S)[0]
    ps = re.findall(r'<w:p[ >].*?</w:p>', tc, re.S)
    t2 = t2.replace(tc, tc.replace(''.join(ps[1:]), '') if len(ps) > 1 else tc, 1)
    t2 = decision(t2, d['dec'])
    b = b.replace(t, t2, 1)
    b = re.sub(r'Fuente: SIPAD-31 y SIPAD-103\. Elaboración propia\.', escape(d['nota']), b, count=1)
    add += b
x = x[:blk_end] + add + x[blk_end:]
open(DOC, 'w', encoding='utf-8').write(x)
print('ok', tabn)
