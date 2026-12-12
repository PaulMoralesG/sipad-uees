#!/usr/bin/env python3
"""Informe del Sprint 4 a partir del Informe del Sprint 3."""
import re, json, sys
sys.path.insert(0, '/tmp/dv5')
L = open('/tmp/dv5/lib.py', encoding='utf-8').read()
L = (L.replace("SRC = '/tmp/dv5/un'", "SRC = '/tmp/dv5/inf_un'").replace("OUT = '/tmp/dv5/s4'", "OUT = '/tmp/dv5/inf4'")
      .replace("'/tmp/dv5/pages.json'", "'/tmp/dv5/pages_inf.json'").replace('TN = [76]; FN = [69]', 'TN = [0]; FN = [0]')
      .replace("rIdS4", "rIdI4").replace("f's4_", "f'i4_").replace('_S4_Toc', '_I4_Toc'))
exec(L)
import importlib, content4 as K

def numerar(content, t0, f0):
    T, F = {}, {}
    t, f = t0, f0
    for it in content:
        if it[0] == 'tabla': t += 1; T[it[1]] = t
        elif it[0] in ('fig', 'figpend'): f += 1; F[it[1]] = f
    return T, F
def subs(txt, T, F):
    txt = txt.replace('{CORTE}', K.CORTE)
    txt = re.sub(r'\{T:(\w+)\}', lambda m: f'Tabla {T[m.group(1)]}', txt)
    txt = re.sub(r'\{F:(\w+)\}', lambda m: f'Figura {F[m.group(1)]}', txt)
    txt = re.sub(r'las figuras Figura (\d+) a Figura (\d+)', r'las figuras \1 a \2', txt)
    return txt

# Introducción propia del informe (Tabla 1 = integrantes)
INTRO = [
    ('p', 'Este documento reúne el trabajo del Sprint 4, el último del proyecto SIPAD (Sistema de Planificación Académica y Asignación Docente) del '
          'Equipo Scrum 3 de la asignatura Ingeniería de Software II. Presenta el cierre del MVP con el ajuste manual, la aprobación y publicación y la '
          'consulta del horario; el alcance final acordado con el Product Owner; la actualización de las matrices de cronograma, calidad y riesgos y '
          'del control de cambios; las pruebas integrales; el ambiente de producción en Render y la gestión del Sprint en Jira y GitHub. El mismo '
          'contenido se integra al Documento Visión final del proyecto en sus secciones 12 y 13.'),
    ('p', 'Los documentos de soporte se entregan junto con este informe en los formatos proporcionados por la docente: Matriz_de_Cronograma_SIPAD.xlsx, '
          'Metricas_de_Calidad_SIPAD.xlsx, Matriz_de_Riesgo_SIPAD.xlsx, Control_de_Cambios_SIPAD.docx y el Acta de Constitución actualizada. Todos se '
          'conservan además en el repositorio del proyecto (docs/sprint4).'),
    ('tabla', 'equipo', 'Integrantes y roles del Equipo Scrum 3', ['Integrante', 'Rol en el proyecto', 'Responsabilidad en el Sprint 4'], [
        ('Paúl Andrés Morales García', 'Scrum Master', 'Seguimiento en Jira y GitHub, integración por Pull Request, documentación final, exposición y entrega'),
        ('Edwin Xavier Baque Gutiérrez', 'Product Owner', 'Decisiones de alcance del MVP y aceptación de las historias'),
        ('Alejandro Salgado Gaspar', 'QA y arquitectura', 'QA de cada Pull Request, pruebas integrales y bloqueo del ajuste fuera de la disponibilidad'),
        ('Wilson Fidel Muñoz Recalde', 'Backend', 'Lógica del ajuste manual con validación de choques (HU12)'),
        ('Christian Ricardo Cela Figueroa', 'Backend', 'Flujo de estados del horario (HU13), consulta del publicado (HU14) y datos de demostración'),
        ('Cristian David Mejía Guillén', 'Frontend', 'Pantallas de HU12, HU13 y HU14, confirmaciones y accesibilidad base'),
        ('Steven Montenegro Montenegro Torres', 'Frontend', 'Wireframes de HU12 y revisión visual móvil de las pantallas'),
    ], [2700, 1700, 4672], 'Fuente: Acta de Constitución y asignación de tareas en Jira. Elaboración propia.'),
]
CONT = INTRO + [it for it in K.C if it[0] != 'sec']
T, F = numerar(CONT, 0, 0)
B = []
n = 0
first = True
for it in CONT:
    k = it[0]
    if first:
        n = 1; b0, a0 = bm(); TOC.append((2, '1. Introducción', a0))
        B.append('<w:p><w:pPr><w:pStyle w:val="Heading2"/><w:spacing w:before="240" w:after="120"/><w:jc w:val="center"/><w:rPr></w:rPr></w:pPr>'
                 f'<w:bookmarkStart w:id="{b0}" w:name="{a0}"/><w:bookmarkEnd w:id="{b0}"/>{run("1. Introducción")}</w:p>')
        first = False
    if k == 'sub':
        n += 1; B.append(h2(f'{n}. {it[1]}'))
    elif k == 'p': B.append(p(subs(it[1], T, F)))
    elif k == 'pend': B.append(pend(subs(it[1], T, F)))
    elif k == 'tabla':
        _, key, title, hd, rows, w, note = it
        B.append(tabla(title, hd, rows, w, subs(note, T, F)))
        assert TN[0] == T[key]
    elif k == 'fig':
        _, key, title, png, note = it
        B.append(figura(title, png, subs(note, T, F)))
    elif k == 'figpend':
        _, key, title, what = it
        B.append(figura_pend(title, what))
REFS = f'{n + 1}. Referencias'
NEW = ''.join(B)

# cuerpo: desde el Heading2 «1. Introducción» hasta el Heading2 «13. Referencias»
s = re.search(r'<w:p><w:pPr><w:pStyle w:val="Heading2"/>(?:(?!</w:p>).)*?1\. Introducción</w:t></w:r></w:p>', x, re.S).start()
e = [m for m in re.finditer(r'<w:p[ >](?:(?!</w:p>).)*?13\. Referencias</w:t></w:r></w:p>', x, re.S)][-1]
refp = e.group(0).replace('13. Referencias', REFS)
x = x[:s] + NEW + refp + x[e.end():]

# índice: reemplaza las líneas TOC2 del Sprint 3
toc = list(re.finditer(r'<w:p><w:pPr><w:pStyle w:val="TOC2"/>.*?</w:p>', x, re.S))
reftoc = [m for m in toc if '13. Referencias' in m.group(0)][0].group(0).replace('13. Referencias', REFS)
if REFS in PAGES: reftoc = re.sub(r'<w:tab/><w:t>\d*</w:t>', f'<w:tab/><w:t>{PAGES[REFS]}</w:t>', reftoc)
def toc_line(text, anchor, page):
    return ('<w:p><w:pPr><w:pStyle w:val="TOC2"/><w:tabs><w:tab w:val="clear" w:pos="9077"/><w:tab w:val="right" w:pos="9359" w:leader="dot"/></w:tabs><w:rPr></w:rPr></w:pPr>'
            f'<w:hyperlink w:anchor="{anchor}"><w:r><w:rPr><w:webHidden/><w:rStyle w:val="IndexLink"/><w:i w:val="false"/></w:rPr><w:t>{escape(text)}</w:t></w:r>'
            f'<w:r><w:rPr><w:rStyle w:val="IndexLink"/></w:rPr><w:tab/><w:t>{page}</w:t></w:r></w:hyperlink></w:p>')
lines = ''.join(toc_line(t, a, PAGES.get(t, '')) for l, t, a in TOC) + reftoc
fld = re.search(r'</w:pPr>(.*?)<w:hyperlink', toc[0].group(0), re.S).group(1)
assert 'fldCharType="begin"' in fld
lines = lines.replace('<w:rPr></w:rPr></w:pPr>', '<w:rPr></w:rPr></w:pPr>' + fld, 1)
x = x[:toc[0].start()] + lines + x[toc[-1].end():]

# portada
def rep(a, b, count=1):
    global x
    assert a in x, a
    x = x.replace(a, b, count)
rep('Informe del Sprint 3: construcción del MVP y gestión del proyecto', 'Informe del Sprint 4: cierre del MVP, pruebas integrales y entrega final')
rep('Equipo Scrum 3 – Sprint 3', 'Equipo Scrum 3 – Sprint 4')
rep('2 de diciembre de 2026', '11 de diciembre de 2026')
rep('Informe del Sprint 3: Sistema de Planificación', 'Informe del Sprint 4: Sistema de Planificación')
res = re.search(r'En el Sprint 3 \(21/11 al 05/12/2026\).*?11 de las 12 historias del Sprint\.', x, re.S)
x = x[:res.start()] + escape('En el Sprint 4 (05/12 al 11/12/2026) el equipo completa el MVP de SIPAD con el ajuste manual, la aprobación y publicación y la consulta del horario, cierra el alcance con el Product Owner, ejecuta las pruebas integrales y deja el sistema en producción en Render. Al 11/12, las 15 historias del MVP están finalizadas con QA en Render y 24 de las 26 tareas del Sprint están cerradas; las dos restantes, la guía de usuario y la entrega en Blackboard, se cierran con la subida.') + x[res.end():]
# tabla de actividades: deja la primera fila de datos como plantilla
tb = re.search(r'<w:tbl>(?:(?!</w:tbl>).)*?Planificación del Sprint 3 en la tutoría.*?</w:tbl>', x, re.S)
tbl = tb.group(0)
rows = re.findall(r'<w:tr[ >].*?</w:tr>', tbl, re.S)
head, tpl = rows[0], rows[1]
def mk(a, f):
    r = tpl.replace('Planificación del Sprint 3 en la tutoría', escape(a))
    return r.replace('21/11/2026', f)
act = [('Clase de UX con la docente y arranque del Sprint 4', '05/12/2026'), ('Integración de develop en main (cierre del Sprint 3)', '06/12/2026'),
       ('HU12, HU13 y HU14 integradas y desplegadas en Render', '07/12/2026'), ('Decisiones de alcance del MVP del Product Owner', '07/12/2026'),
       ('Pruebas integrales del MVP', '09/12/2026'), ('Cierre de HU13 y HU14 con QA en Render y congelamiento del código', '10/12/2026'), ('Retrospectiva del equipo', '11/12/2026'), ('Entrega del Sprint 4 en Blackboard', '11/12/2026'), ('Presentación final del proyecto', '12/12/2026')]
newtbl = tbl[:tbl.index(rows[1])] + ''.join(mk(a, f) for a, f in act) + tbl[tbl.index(rows[-1]) + len(rows[-1]):]
x = x[:tb.start()] + newtbl + x[tb.end():]
for hf in os.listdir(f'{OUT}/word'):
    if hf.startswith(('header', 'footer')) and hf.endswith('.xml'):
        pth = f'{OUT}/word/{hf}'; h = open(pth, encoding='utf-8').read()
        h2_ = h.replace('Sprint 3', 'Sprint 4')
        if h2_ != h: open(pth, 'w', encoding='utf-8').write(h2_)

# imágenes del Sprint 3 que ya no se usan: se quitan de media y de las relaciones
open(DOC, 'w', encoding='utf-8').write(x)
rp = f'{OUT}/word/_rels/document.xml.rels'
r = open(rp, encoding='utf-8').read()
r = r.replace('</Relationships>', ''.join(RELS) + '</Relationships>')
used = set(re.findall(r'r:(?:embed|id)="([^"]+)"', x))
def keep(m):
    rel = m.group(0)
    if 'relationships/image' in rel:
        rid = re.search(r'Id="([^"]+)"', rel).group(1)
        if rid not in used:
            tgt = re.search(r'Target="([^"]+)"', rel).group(1)
            try: os.remove(f'{OUT}/word/{tgt}')
            except FileNotFoundError: pass
            return ''
    return rel
r = re.sub(r'<Relationship [^>]*/>', keep, r)
open(rp, 'w', encoding='utf-8').write(r)
print('tablas', TN[0], 'figuras', FN[0], 'secciones', n, REFS)
