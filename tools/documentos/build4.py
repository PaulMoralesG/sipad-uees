#!/usr/bin/env python3
"""Documento Visión final (Sprint 4) a partir del Documento Visión del Sprint 3."""
import re, json, sys
sys.path.insert(0, '/tmp/dv5')
exec(open('/tmp/dv5/lib.py', encoding='utf-8').read())
import content4 as K

# ------------------------------------------------ numeración y render del contenido
def numerar(content, t0, f0, s0):
    """Asigna números a tablas, figuras y secciones según el orden."""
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
    # «La Tabla» / «la Figura» y «las figuras Figura 74 a Figura 77»
    txt = re.sub(r'las figuras Figura (\d+) a Figura (\d+)', r'las figuras \1 a \2', txt)
    return txt

T, F = numerar(K.C, TN[0], FN[0], 12)
B = []
sec, sub = 11, 0
for it in K.C:
    k = it[0]
    if k == 'sec':
        sec += 1; sub = 0
        B.append(h2(f'{sec}. {it[1]}'))
    elif k == 'sub':
        sub += 1
        B.append(h3(f'{sec}.{sub} {it[1]}'))
    elif k == 'p':
        B.append(p(subs(it[1], T, F)))
    elif k == 'pend':
        B.append(pend(subs(it[1], T, F)))
    elif k == 'tabla':
        _, key, title, hd, rows, w, note = it
        B.append(tabla(title, hd, rows, w, subs(note, T, F)))
        assert TN[0] == T[key], (key, TN[0], T[key])
    elif k == 'fig':
        _, key, title, png, note = it
        B.append(figura(title, png, subs(note, T, F)))
    elif k == 'figpend':
        _, key, title, what = it
        B.append(figura_pend(title, what))
NEW = ''.join(B)
REFS = f'{sec + 1}. Referencias'

# ------------------------------------------------ inserción antes de Referencias
refs = [m for m in re.finditer(r'<w:p[ >](?:(?!</w:p>).)*?12\. Referencias</w:t></w:r></w:p>', x, re.S)]
rstart = refs[-1].start()
tail = x[rstart:].replace('12. Referencias', REFS, 1)
x = x[:rstart] + NEW + tail

# ------------------------------------------------ índice
def toc_line(level, text, anchor, page):
    sty = 'TOC2' if level == 2 else 'TOC3'
    clear = '9077' if level == 2 else '8793'
    return (f'<w:p><w:pPr><w:pStyle w:val="{sty}"/><w:tabs><w:tab w:val="clear" w:pos="{clear}"/><w:tab w:val="right" w:pos="9359" w:leader="dot"/></w:tabs><w:rPr></w:rPr></w:pPr>'
            f'<w:hyperlink w:anchor="{anchor}"><w:r><w:rPr><w:webHidden/><w:rStyle w:val="IndexLink"/><w:i w:val="false"/></w:rPr><w:t>{escape(text)}</w:t></w:r>'
            f'<w:r><w:rPr><w:rStyle w:val="IndexLink"/></w:rPr><w:tab/><w:t>{page}</w:t></w:r></w:hyperlink></w:p>')
m = re.search(r'<w:p><w:pPr><w:pStyle w:val="TOC2"/>(?:(?!</w:p>).)*?12\. Referencias</w:t>(?:(?!</w:p>).)*?</w:p>', x, re.S)
old = m.group(0)
lines = ''.join(toc_line(l, t, a, PAGES.get(t, '')) for l, t, a in TOC)
newref = old.replace('12. Referencias', REFS)
x = x[:m.start()] + lines + newref + x[m.end():]
def _fix(mm):
    para = mm.group(0)
    t = ''.join(re.findall(r'<w:t>([^<]*)</w:t>', para)[:1]).replace('&amp;', '&')
    if t in PAGES:
        para = re.sub(r'(<w:tab/><w:t>)\d*(</w:t>)', lambda q: q.group(1) + PAGES[t] + q.group(2), para)
    return para
x = re.sub(r'<w:p><w:pPr><w:pStyle w:val="TOC[23]"/>.*?</w:p>', _fix, x, flags=re.S)

# ------------------------------------------------ portada
def rep(a, b, count=1):
    global x
    assert a in x, a
    x = x.replace(a, b, count)
rep('Especificación de Requisitos de Software – Sprints 1, 2 y 3', 'Especificación de Requisitos de Software – Sprints 1 a 4 (entrega final)')
rep('Equipo Scrum 3 – Sprint 3', 'Equipo Scrum 3 – Sprint 4')
rep('2 de diciembre de 2026', '11 de diciembre de 2026')

# Metas medibles y alcanzables de la matriz de calidad (observación de la docente a la entrega anterior): se ajusta también la tabla del Sprint 3
def _celda_texto(tc):
    return ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', tc))
def _set_celda(tc, texto):
    paras = re.findall(r'<w:p[ >].*?</w:p>', tc, re.S)
    p0 = paras[0]
    m_ = re.search(r'<w:r>(?:(?!</w:r>).)*?<w:t[^>]*>.*?</w:t></w:r>', p0, re.S)
    rpr_ = re.search(r'<w:rPr>.*?</w:rPr>', m_.group(0), re.S) if m_ else None
    rpr_ = rpr_.group(0) if rpr_ else ''
    ppr_ = re.search(r'<w:pPr>.*?</w:pPr>', p0, re.S)
    ppr_ = ppr_.group(0) if ppr_ else ''
    newp = f'<w:p>{ppr_}<w:r>{rpr_}<w:t xml:space="preserve">{escape(texto)}</w:t></w:r></w:p>'
    a_ = tc.index(paras[0]); b_ = tc.index(paras[-1]) + len(paras[-1])
    return tc[:a_] + newp + tc[b_:]
CONTENT_D4 = 'Historias del MVP en estado Finalizada en Jira con la Definición de Hecho cumplida (criterios de aceptación verificados por QA, PR integrado en develop y validación en Render) / historias del MVP comprometidas al corte. Una historia aceptada con salvedad del PO cuenta como no terminada y se explica aparte. Cumple ≥ 0,90; parcial 0,70 a 0,89; no cumple < 0,70'
CONTENT_D5 = 'PR integrados en develop en el período medido con aprobación del QA registrada en el propio PR, con su evidencia de pruebas / PR integrados en develop en el mismo período. Los PR del propio QA y los de solo documentación cuentan en el denominador y se explican como excepción; los absorbidos por otro PR no se cuentan. Cumple ≥ 0,90; parcial 0,70 a 0,89; no cumple < 0,70'
CONTENT_D6 = 'Pruebas aprobadas / pruebas ejecutadas en la corrida completa de la suite de Django sobre el commit de corte de develop, medida por motor (SQLite local y PostgreSQL 16). Las omitidas por diseño no entran en el denominador y se informan aparte; todo fallo se registra en Jira con su causa. Cumple ≥ 0,98; parcial 0,95 a 0,97; no cumple < 0,95'
_METAS = [(('Historias', 'terminadas', 'Definición de Hecho'), CONTENT_D4, '0,90'),
          (('Pull Requests', 'revisión independiente', 'PR integrados'), None, '0,90'),
          (('Pruebas', 'automatizadas', 'SQLite y PostgreSQL'), CONTENT_D6, '0,98')]
_n_met = 0
for _row in re.findall(r'<w:tr[ >].*?</w:tr>', x, re.S):
    _tcs = re.findall(r'<w:tc>.*?</w:tc>', _row, re.S)
    if len(_tcs) < 6: continue
    _txt = ' '.join(_celda_texto(t) for t in _tcs)
    if 'Resultado' in _txt: continue
    for _keys, _defn, _meta in _METAS:
        if all(k in _txt for k in _keys) and _celda_texto(_tcs[3]).strip() == '1,00':
            _nr = _row.replace(_tcs[3], _set_celda(_tcs[3], _meta), 1)
            if _defn:
                _nr = _nr.replace(_tcs[2], _set_celda(_tcs[2], _defn), 1)
            elif 'Pull Requests' in _keys:
                _d = CONTENT_D5
                _nr = _nr.replace(_tcs[2], _set_celda(_tcs[2], _d), 1)
            x = x.replace(_row, _nr, 1); _n_met += 1
assert _n_met == 3, _n_met
rs = 'En el Sprint 3 se construyen las funciones base del MVP y se gestionan el cronograma, la calidad, los riesgos y los cambios del proyecto.'
rep(rs, rs + ' En el Sprint 4 se completan el ajuste manual, la aprobación y publicación y la consulta del horario, se ejecutan las pruebas integrales y el MVP queda en producción en Render.')
tm = re.search(r'<w:tr>(?:(?!<w:tr>).)*?Demo del incremento del Sprint 3 con la docente(?:(?!<w:tr>).)*?</w:tr>', x, re.S)
row = tm.group(0)
def mk(a, f):
    r = row.replace('Demo del incremento del Sprint 3 con la docente', escape(a))
    return r.replace('05/12/2026', f)
newrows = (mk('Clase de UX con la docente y arranque del Sprint 4', '05/12/2026')
           + mk('HU12, HU13 y HU14 integradas y desplegadas en Render', '07/12/2026')
           + mk('Pruebas integrales del MVP', '09/12/2026')
           + mk('Entrega final en Blackboard', '11/12/2026')
           + mk('Presentación final del proyecto', '12/12/2026'))
x = x[:tm.start()] + newrows + x[tm.end():]
# encabezado de página, si lo tiene
for hf in os.listdir(f'{OUT}/word'):
    if hf.startswith(('header', 'footer')) and hf.endswith('.xml'):
        pth = f'{OUT}/word/{hf}'
        h = open(pth, encoding='utf-8').read()
        h2_ = h.replace('Sprints 1, 2 y 3', 'Sprints 1 a 4')
        if h2_ != h: open(pth, 'w', encoding='utf-8').write(h2_)

open(DOC, 'w', encoding='utf-8').write(x)
rp = f'{OUT}/word/_rels/document.xml.rels'
r = open(rp, encoding='utf-8').read()
r = r.replace('</Relationships>', ''.join(RELS) + '</Relationships>')
open(rp, 'w', encoding='utf-8').write(r)
json.dump([t for l, t, a in TOC] + [REFS], open('/tmp/dv5/toc_titles.json', 'w'), ensure_ascii=False)
print('tablas', T, 'figuras', F, 'toc', len(TOC))
