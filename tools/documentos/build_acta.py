#!/usr/bin/env python3
"""Acta de Constitución actualizada (Sprint 4): alcance final, calidad, cambios y riesgos como restricción."""
import re, shutil, json, os
from xml.sax.saxutils import escape
SRC, OUT = '/tmp/dv5/acta_un', '/tmp/dv5/acta4'
shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(SRC, OUT)
DOC = f'{OUT}/word/document.xml'
x = open(DOC, encoding='utf-8').read()
PAGES = json.load(open('/tmp/dv5/pages_acta.json')) if os.path.exists('/tmp/dv5/pages_acta.json') else {}

def ptext(p): return ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))
def find_para(start_text):
    for m in re.finditer(r'<w:p[ >](?:(?!<w:p[ >]).)*?</w:p>', x, re.S):
        if ptext(m.group(0)).startswith(start_text): return m
    raise SystemExit('no encontrado: ' + start_text)
def with_text(p, text):
    rpr = re.search(r'<w:r>\s*(<w:rPr>.*?</w:rPr>)?\s*<w:t', p, re.S)
    rpr = rpr.group(1) or '' if rpr else ''
    ppr = re.search(r'<w:pPr>.*?</w:pPr>', p, re.S)
    ppr = ppr.group(0) if ppr else ''
    return f'<w:p>{ppr}<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
def replace_para(start_text, new_text):
    global x
    m = find_para(start_text)
    x = x[:m.start()] + with_text(m.group(0), new_text) + x[m.end():]
def add_after(start_text, texts):
    global x
    m = find_para(start_text)
    x = x[:m.end()] + ''.join(with_text(m.group(0), t) for t in texts) + x[m.end():]
def rep(a, b):
    global x
    assert a in x, a
    x = x.replace(a, b, 1)

# portada
rep('Equipo Scrum 3 – Sprint 2', 'Equipo Scrum 3 – Sprint 4')
rep('21 de noviembre de 2026 (versión corregida: 25 de noviembre de 2026)', '21 de noviembre de 2026 (versión corregida: 25 de noviembre de 2026; actualizada: 11 de diciembre de 2026)')
replace_para('Guayaquil, 21 de noviembre de 2026', 'Guayaquil, 21 de noviembre de 2026 · Versión corregida: 25 de noviembre de 2026 · Actualización: 11 de diciembre de 2026')

# criterios de aceptación
rep('la coordinación académica registra o carga desde Excel las carreras, cursos, docentes, aulas y la demanda del período, sin usar hojas de cálculo aparte.', 'la coordinación académica registra en el sistema las carreras, cursos, docentes, aulas y la demanda del período, sin usar hojas de cálculo aparte. La carga masiva de la demanda desde Excel se acordó para una versión posterior (07/12/2026).')

# alcance
replace_para('Carga de la demanda académica desde archivos Excel', 'Registro de la demanda académica en el sistema. La carga masiva desde archivos Excel o CSV pasa a una versión posterior por acuerdo con la Dirección Académica (07/12/2026).')
replace_para('Funciones opcionales, sin fecha comprometida', 'Sistema en la nube con actualización automática y correos del sistema (recuperación de contraseña y confirmación de disponibilidad).')
add_after('Calificaciones y aula virtual.', [
    'Carga masiva de la demanda desde archivos Excel o CSV (versión posterior).',
    'Reportes de carga horaria y costo por docente, sincronización con el sistema académico por API, notificaciones por correo de la publicación y panel de indicadores (versión posterior, sujetos a acuerdo con la Dirección Académica).',
])
add_after('La integración por API depende de la entrega de TI', [
    'Calidad: el sistema se acepta según los criterios de aceptación de esta Acta y los estándares de calidad acordados (seguridad del acceso, uso desde computadora y celular, y protección de los datos); cada cambio se prueba antes de entregarse.',
    'Control de cambios: cualquier cambio a lo acordado en esta Acta (funciones, fechas o criterios de aceptación) se solicita por escrito, se evalúa su impacto en tiempo, costo y calidad, y solo se aplica con la aprobación de la Dirección Académica.',
    'Gestión de riesgos: los riesgos del proyecto se revisan en cada fecha de entrega y se informan a la Dirección Académica con su plan de respuesta.',
])


# actualización del 10/12: acuerdos posteriores
replace_para('Consulta del horario: docentes y estudiantes ven el horario', 'Consulta del horario: docentes y estudiantes ven el horario publicado desde la computadora o el celular, y pueden imprimirlo o descargarlo en PDF. Cada estudiante ve solo el horario de su carrera y nivel (acuerdo del 09/12/2026).')
replace_para('Capacitación y manual: se entregan el manual de usuario', 'Capacitación y manual: se entregan una guía de usuario por cargo y una sesión de capacitación para coordinadores, directores de carrera y docentes, que se realiza en la presentación final del 12/12/2026.')
replace_para('Consultas de horarios, roles de acceso y registro', 'Consultas de horarios, roles de acceso y registro de las acciones en la bitácora, que consulta el administrador del sistema.')
add_after('Carga masiva de la demanda desde archivos Excel o CSV (versión posterior).', [
    'Pantalla propia para consultar la bitácora y limitar que el director de carrera consulte la demanda y prepare propuestas solo de sus carreras; en la versión 1.0 aprueba y rechaza únicamente las de sus carreras (versión posterior, acuerdo del 09/12/2026).',
])

# páginas del índice
def _fix(mm):
    para = mm.group(0)
    t = ptext(para)
    t = re.sub(r'\d+$', '', t)
    if t in PAGES:
        para = re.sub(r'(<w:t>)\d+(</w:t>)(?!.*<w:t>)', lambda q: q.group(1) + PAGES[t] + q.group(2), para, flags=re.S)
    return para
x = re.sub(r'<w:p><w:pPr><w:pStyle w:val="(?:TOC|Contents|Índice)\w*"/>.*?</w:p>', _fix, x, flags=re.S)
open(DOC, 'w', encoding='utf-8').write(x)
print('ok')
