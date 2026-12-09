"""Exportación del horario publicado con los mismos filtros de Mi horario."""
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, TableStyle


def construir_pdf_horario(contexto):
    horario = contexto["horario"]
    titulo = f'Horario publicado {contexto["periodo"].codigo}'
    detalle = [horario.carrera.nombre, f"Versión {horario.version}"]
    if contexto["nivel"] is not None:
        detalle.append(f'Nivel {contexto["nivel"]}')
    if contexto["paralelo"]:
        detalle.append(f'Paralelo {contexto["paralelo"]}')
    detalle.extend(
        f"{etiqueta} {nombre}"
        for etiqueta, opciones, seleccionado in (
            ("Docente", contexto["docentes"], contexto["docente_id"]),
            ("Aula", contexto["aulas"], contexto["aula_id"]),
        )
        for clave, nombre in opciones
        if clave == seleccionado
    )

    archivo = BytesIO()
    margen = 14 * mm
    documento = SimpleDocTemplate(
        archivo, pagesize=landscape(A4), title=titulo,
        leftMargin=margen, rightMargin=margen, topMargin=margen, bottomMargin=margen,
    )
    vino = colors.HexColor("#791632")
    gris = colors.HexColor("#595959")
    encabezado = ParagraphStyle(
        "Título", fontName="Helvetica-Bold", fontSize=16, leading=19, textColor=vino, spaceAfter=5,
    )
    subtitulo = ParagraphStyle("Filtros", fontSize=10, leading=13, spaceAfter=12)
    clase = ParagraphStyle("Clase", fontSize=9, leading=12, spaceAfter=4)
    docente = ParagraphStyle("Docente", parent=clase, textColor=gris, fontSize=8)
    contenido = [
        Paragraph(escape(titulo), encabezado),
        Paragraph(escape(" · ".join(detalle)), subtitulo),
    ]
    if contexto["total_bloques"]:
        dias = contexto["dias_semana"]
        filas = [["Hora", *(dia["nombre"] for dia in dias)]]
        for fila in contexto["filas_semana"]:
            celdas = [f'{fila["inicio"]:%H:%M} – {fila["fin"]:%H:%M}']
            for asignaciones in fila["celdas"]:
                bloques = []
                for asignacion in asignaciones:
                    curso = asignacion.paralelo.demanda.curso.nombre
                    paralelo = asignacion.paralelo.codigo
                    aula = asignacion.recurso.codigo
                    bloques.extend((
                        Paragraph(escape(f"{curso} ({paralelo}) · {aula}"), clase),
                        Paragraph(escape(asignacion.docente.nombres), docente),
                    ))
                celdas.append(bloques or "—")
            filas.append(celdas)
        tabla = LongTable(filas, colWidths=[78, *([None] * len(dias))], repeatRows=1, splitInRow=1)
        tabla.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), vino),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c5c5c5")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        contenido.append(tabla)
    else:
        contenido.append(Paragraph("No hay clases con los filtros elegidos.", subtitulo))
    documento.build(contenido)
    archivo.seek(0)
    return archivo
