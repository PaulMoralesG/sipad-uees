#!/usr/bin/env python3
"""Genera el Documento Visión del Sprint 3 a partir del Word del Sprint 2."""
import re, shutil, sys, os, json
from xml.sax.saxutils import escape
from PIL import Image

SRC = '/tmp/dv5/un'          # Word del Sprint 2 desempaquetado (se copia)
OUT = '/tmp/dv5/s4'
WF = '/tmp/dv5/img'           # PNG de wireframes del Sprint 3
PAGES = json.load(open('/tmp/dv5/pages.json')) if os.path.exists('/tmp/dv5/pages.json') else {}

shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC, OUT)
DOC = f'{OUT}/word/document.xml'
x = open(DOC, encoding='utf-8').read()

# ---------------------------------------------------------------- utilidades
BM = [12000]
TOC = []          # (nivel, texto, ancla)
def bm():
    BM[0] += 1
    return BM[0], f'_S4_Toc{BM[0]}'

def run(t, b=False, i=False, sz=None, hl=False):
    rp = '<w:b/>' if b else '<w:b w:val="false"/>'
    rp += '<w:i/>' if i else '<w:i w:val="false"/>'
    if hl: rp += '<w:highlight w:val="yellow"/>'
    if sz: rp += f'<w:sz w:val="{sz}"/>'
    return f'<w:r><w:rPr>{rp}</w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>'

def h2(t):
    n, a = bm(); TOC.append((2, t, a))
    return (f'<w:p><w:pPr><w:pStyle w:val="Heading2"/><w:pageBreakBefore/><w:spacing w:before="240" w:after="120"/>'
            f'<w:jc w:val="center"/><w:rPr></w:rPr></w:pPr><w:bookmarkStart w:id="{n}" w:name="{a}"/>'
            f'<w:bookmarkEnd w:id="{n}"/>{run(t)}</w:p>')

def h3(t):
    n, a = bm(); TOC.append((3, t, a))
    return (f'<w:p><w:pPr><w:pStyle w:val="Heading3"/><w:spacing w:before="240" w:after="120"/><w:rPr></w:rPr></w:pPr>'
            f'<w:bookmarkStart w:id="{n}" w:name="{a}"/><w:bookmarkEnd w:id="{n}"/>{run(t)}</w:p>')

def h4(t):
    return ('<w:p><w:pPr><w:pStyle w:val="Normal"/><w:keepNext w:val="true"/><w:spacing w:lineRule="auto" '
            f'w:line="480" w:before="0" w:after="0"/><w:rPr></w:rPr></w:pPr>{run(t, b=True)}</w:p>')

def p(t):
    return ('<w:p><w:pPr><w:pStyle w:val="Normal"/><w:spacing w:lineRule="auto" w:line="480" w:before="0" w:after="0"/>'
            f'<w:ind w:firstLine="720"/><w:jc w:val="left"/><w:rPr></w:rPr></w:pPr>{run(t)}</w:p>')

def pend(t):
    return ('<w:p><w:pPr><w:pStyle w:val="Normal"/><w:spacing w:lineRule="auto" w:line="480" w:before="0" w:after="0"/>'
            f'<w:jc w:val="left"/><w:rPr></w:rPr></w:pPr>{run("[Pendiente] " + t, b=True, hl=True)}</w:p>')

def nota(t):
    return ('<w:p><w:pPr><w:pStyle w:val="Normal"/><w:spacing w:lineRule="auto" w:line="480" w:before="0" w:after="0"/>'
            f'<w:rPr></w:rPr></w:pPr>{run("Nota. ", i=True, sz=18)}{run(t, sz=18)}</w:p>')

def cap(kind, n, title):
    k = ('<w:p><w:pPr><w:pStyle w:val="Normal"/><w:keepNext w:val="true"/><w:spacing w:lineRule="auto" w:line="480" '
         'w:before="0" w:after="0"/><w:rPr></w:rPr></w:pPr>')
    return k + run(f'{kind} {n}', b=True) + '</w:p>' + k + run(title, i=True) + '</w:p>'

TN = [76]; FN = [69]
def tabla(title, headers, rows, widths, note):
    TN[0] += 1
    assert sum(widths) <= 9072, sum(widths)
    def cell(t, w, head=False):
        shd = '<w:shd w:color="auto" w:fill="791632" w:val="clear"/>' if head else ''
        rp = ('<w:b/>' if head else '<w:b w:val="false"/>') + '<w:i w:val="false"/>'
        if head: rp += '<w:color w:val="FFFFFF"/>'
        rp += '<w:kern w:val="0"/><w:sz w:val="17"/><w:szCs w:val="22"/>'
        paras = ''.join(
            '<w:p><w:pPr><w:pStyle w:val="Normal"/><w:widowControl/><w:suppressAutoHyphens w:val="true"/>'
            '<w:spacing w:lineRule="auto" w:line="240" w:before="0" w:after="0"/>'
            f'<w:jc w:val="{"center" if head else "left"}"/><w:rPr><w:kern w:val="0"/><w:szCs w:val="22"/></w:rPr></w:pPr>'
            f'<w:r><w:rPr>{rp}</w:rPr><w:t xml:space="preserve">{escape(line)}</w:t></w:r></w:p>'
            for line in str(t).split('\n'))
        return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/><w:tcBorders></w:tcBorders>{shd}</w:tcPr>{paras}</w:tc>'
    grid = ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    trs = '<w:tr><w:trPr><w:tblHeader w:val="true"/><w:cantSplit/></w:trPr>' + ''.join(cell(h, w, True) for h, w in zip(headers, widths)) + '</w:tr>'
    for r in rows:
        assert len(r) == len(headers), r
        trs += '<w:tr><w:trPr><w:cantSplit/></w:trPr>' + ''.join(cell(c, w) for c, w in zip(r, widths)) + '</w:tr>'
    tbl = ('<w:tbl><w:tblPr><w:tblStyle w:val="Tablaconcuadrcula"/>'
           f'<w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:jc w:val="center"/><w:tblInd w:w="0" w:type="dxa"/>'
           '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/>'
           '<w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar>'
           '<w:tblLook w:val="04a0" w:noHBand="0" w:noVBand="1" w:firstColumn="1" w:lastRow="0" w:lastColumn="0" w:firstRow="1"/>'
           f'</w:tblPr><w:tblGrid>{grid}</w:tblGrid>{trs}</w:tbl>')
    return cap('Tabla', TN[0], title) + tbl + nota(note)

RELS = []
def figura(title, png, note, maxw=5760720, maxh=4300000):
    FN[0] += 1
    rid = f'rIdS4{FN[0]}'
    name = f's4_{os.path.basename(png)}'
    shutil.copy(png, f'{OUT}/word/media/{name}')
    RELS.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/>')
    w, h = Image.open(png).size
    cx = maxw; cy = int(cx * h / w)
    if cy > maxh: cy = maxh; cx = int(cy * w / h)
    did = 7000 + FN[0]
    img = ('<w:p><w:pPr><w:pStyle w:val="Normal"/><w:keepNext w:val="true"/><w:jc w:val="center"/><w:rPr></w:rPr></w:pPr><w:r><w:rPr></w:rPr><w:drawing>'
           f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
           f'<wp:docPr id="{did}" name="Imagen S4 {FN[0]}" descr="{escape(title)}"></wp:docPr><wp:cNvGraphicFramePr>'
           '<a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
           '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
           f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{did}" name="Imagen S4 {FN[0]}" descr=""></pic:cNvPr>'
           '<pic:cNvPicPr><a:picLocks noChangeAspect="1" noChangeArrowheads="1"/></pic:cNvPicPr></pic:nvPicPr>'
           f'<pic:blipFill><a:blip r:embed="{rid}"></a:blip><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
           f'<pic:spPr bwMode="auto"><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
           '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
    return cap('Figura', FN[0], title) + img + nota(note)

def figura_pend(title, what):
    FN[0] += 1
    return cap('Figura', FN[0], title) + pend(what)

