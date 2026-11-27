import os
from io import BytesIO
from datetime import datetime
from flask import send_file
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Table,
    TableStyle,
    Spacer,
    Image as PlatypusImage,
)
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import Color, black, blue

import io
import qrcode
from PIL import Image, ImageEnhance

# Supón que ya tienes este modelo definido
from modules.db.orden_repository import OrdenRepository



from .. import bp

W, H = A4  # 595 x 842 puntos

def png_with_transparency_to_image_reader(png_path, bg_color=(217, 242, 208)):
    img = Image.open(png_path).convert("RGBA")
    background = Image.new("RGB", img.size, bg_color)
    background.paste(img, mask=img.split()[-1])  # Usa el canal alfa como máscara
    byte_io = io.BytesIO()
    background.save(byte_io, format='PNG')
    byte_io.seek(0)
    return ImageReader(byte_io)

def draw_header(canvas, doc, servicio, orden):
    """Dibuja el encabezado personalizado en cada página."""
    canvas.setFillColorRGB(217/255, 242/255, 208/255)  # Color de relleno claro
    canvas.setStrokeColorRGB(12/255, 68/255, 94/255)    # Color del borde negro   217, 242, 208
    canvas.roundRect(0, 750, 595, 842, 8, stroke=1, fill=1)

    # --- Logo ---
    logo_path = os.path.join(os.getcwd(), "static", "uploads", "empresa", "logo4.png")
    if os.path.exists(logo_path):
        logo_procesado = png_with_transparency_to_image_reader("./static/uploads/empresa/logo4.png")
        canvas.drawImage(logo_procesado, 20, H - 85, width=115, height=65, preserveAspectRatio=True)
    else:
        canvas.setFillColor(colors.red)
        canvas.setFont("Helvetica", 10)
        canvas.drawString(20, H - 90, "Logo no encontrado")
        canvas.setFillColor(colors.black)

    # --- Título principal ---
    canvas.setFont("Helvetica-Bold", 12)
    canvas.setFillColor(colors.Color(96/255, 97/255, 91/255))  # #60615B
    title_lines = ["CERTIFICADO DE TRATAMIENTO", "Y DISPOSICIÓN FINAL"]
    y_pos = H - 30
    for line in title_lines:
        canvas.drawCentredString(W / 2 - 50, y_pos, line)
        y_pos -= 14

    # --- Registro Interno ---
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawCentredString(W / 2 - 50, H - 65, "Registro Interno N° 00004")

    # --- Marco derecho ---
    # canvas.setStrokeColor(colors.Color(44/255, 90/255, 160/255))  
    # canvas.setFillColor(colors.Color(248/255, 249/255, 250/255))  

    canvas.setStrokeColor(colors.Color(0, 0, 0))  
    canvas.setFillColor(colors.Color(209/255, 209/255, 209/255))  

    canvas.roundRect(395, H - 75, 185, 55, 8, stroke=1, fill=1)

   

    canvas.setFillColor(colors.Color(96/255, 97/255, 91/255))
    regs = [
        "R.D N° 00699-2024-MINAM/VMGA/DGGRS",
        "CR.D. N° 01056-2024-MINAM/VMGA/DGGRS",
        "EO-RS-00222-2024-MINAM/VMGA/DGGRS",
        "Licencia de Funcionamiento N° 011-2022-MDQ-GAT"
    ]
    y_reg = H - 35
    for reg in regs:
        canvas.setFont("Helvetica-Bold", 7)
        canvas.drawString(400, y_reg, reg)
        y_reg -= 10

    # --- Línea divisoria ---
    # canvas.setStrokeColor(colors.Color(91/255, 155/255, 212/255))
    # canvas.setLineWidth(5)
    # canvas.line(20, H - 100, W - 20, H - 100)

    # --- Datos del certificado ---
    cert_texts = [f"CTDF-{servicio.certificado_numero}-{orden.fecha_recepcion.year}",
                 f"OTORGADO A:",
                 f"{servicio.cliente.razon_social}",
                 f"RUC: {servicio.cliente.numero_doc}"]

    y_reg = H - 120
    for reg in cert_texts:
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawCentredString(W / 2, y_reg, reg)
        y_reg -= 10

    # --- Texto justificado ---
    texto_constancia = (
        "En cumplimiento del D.S. Nº 001-2022-MINAM, Artículo 87.- registro Autoritativo de empresas "
        "operadoras de residuos sólidos y el Artículo 116.- Instalaciones del relleno de seguridad, "
        "administramos la infraestructura de tratamiento y disposición final de residuos peligrosos "
        "de la gestión no municipal, denominada Relleno de Seguridad Pampa Dorada, por lo tanto; damos certificado de:"
    )
    style = ParagraphStyle(
        name='Justify',
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        alignment=4,  # justify
        textColor=colors.Color(96/255, 97/255, 91/255)
    )
    p = Paragraph(texto_constancia, style)
    w, h = p.wrap(W - 40, 100)
    p.drawOn(canvas, 20, H - 170 - h)

def dibujar_footer2(canvas, page_width, page_height):

    y_base = 40  # Altura desde la parte inferior (origen = abajo)

    qr_data = f"https://ecomistisac.com/verificar"  # o tu URL real
    qr_img_buffer = generate_qr_code(qr_data)
    qr_img = ImageReader(qr_img_buffer)
    # # Posicionar QR dentro del marco derecho (ajusta coordenadas si es necesario)
    canvas.drawImage(qr_img, 508, y_base+10, width=50, height=50, preserveAspectRatio=True)

    footer_color = Color(96/255, 97/255, 91/255)  # #60615B
    margin_lr = 40


    # Línea divisoria (arriba del footer)
    canvas.setStrokeColor(black)
    canvas.setLineWidth(1)
    canvas.line(margin_lr, y_base + 10, page_width - margin_lr, y_base + 10)

    y = y_base   # Primera línea de texto

    # Línea 1
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(footer_color)
    text1 = "INFRAESTRUCTURA DE TRATAMIENTO Y DISPOSICIÓN FINAL DE RESIDUOS PELIGROSOS Y NO PELIGROSOS DE LA GESTIÓN NO"
    canvas.drawCentredString(page_width / 2, y, text1)

    y -= 12
    text2 = "MUNICIPAL ZONA 3, SECTOR PAMPA DORADA, DISTRITO DE QUILCA, PROVINCIA DE CAMANA, DEPARTAMENTO DE AREQUIPA"
    canvas.drawCentredString(page_width / 2, y, text2)

    y -= 12
    contact_text = "Contactos: cel. 998801657 / 974783958 E-mail: "
    email = "comercial@ecomistisac.com"

    canvas.setFont("Helvetica", 8)
    width_contact = canvas.stringWidth(contact_text, "Helvetica", 8)
    width_email = canvas.stringWidth(email, "Helvetica", 8)
    total_width = width_contact + width_email
    x_start = (page_width - total_width) / 2

    canvas.setFillColor(footer_color)
    canvas.drawString(x_start, y, contact_text)

    email_x = x_start + width_contact
    canvas.setFillColor(blue)
    canvas.drawString(email_x, y, email)

    # Subrayado
    underline_y = y - 2
    canvas.line(email_x, underline_y, email_x + width_email, underline_y)

    canvas.setFillColor(black)
def generate_qr_code(data: str) -> BytesIO:
    """Genera un QR como imagen en memoria."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=15,
        border=2,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#263238", back_color="white")
    
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


def generate_certificado_pdf(unique_id: str):
    # === Obtener datos ===
    servicio_list = OrdenRepository.get_ordenservice_by_uniqueid_pdf(unique_id)
    print(servicio_list)
    if not servicio_list:
        raise ValueError("Servicio no encontrado")
    servicio = servicio_list[0]
 
    orden =OrdenRepository.get_orden_by_id(servicio.orden_id)
    print(orden)
    # === Preparar tabla ===
    if servicio.volumen:
        headers = [
            "GUÍA REMITENTE", "N° DE MANIFIESTO", "RESIDUO",
            servicio.metodo, "TICKET", "CÓDIGO", "PESO (KG)", "Volumén"
        ]
        rows = [
            [
                item.guia_remision,
                item.manifiesto_codigo,
                item.descripcion.upper(),
                item.tratamiento,
                f"{item.ticket}-{item.item}",
                item.codigo,
                item.peso,
                item.volumen
            ]
            for item in servicio_list
        ]
        col_widths = [70, 65, 110, 110, 55, 50, 50, 50]
    else:
        headers = [
            "GUÍA REMITENTE", "N° DE MANIFIESTO", "RESIDUO",
            servicio.metodo, "TICKET", "CÓDIGO", "PESO (KG)"
        ]
        rows = [
            [
                item.guia_remision,
                item.manifiesto_codigo,
                item.descripcion.upper(),
                item.tratamiento,
                f"{item.ticket}-{item.item}",
                item.codigo,
                item.peso
            ]
            for item in servicio_list
        ]
        col_widths = [70, 80, 120, 120, 70, 50, 50]

    # === Crear PDF en memoria ===
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=120,  # Dejamos espacio para el header personalizado
        bottomMargin=60,
        leftMargin=20,
        rightMargin=20
    )
    

    # Estilos
    # table_style = TableStyle([
    #     ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.9, 0.9, 0.9)),
    #     ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    #     ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    #     ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    #     ('FONTSIZE', (0, 0), (-1, -1), 6.5),
    #     ('TEXTCOLOR', (0, 1), (-1, -1), colors.Color(96/255, 97/255, 91/255)),
    #     ('GRID', (0, 0), (-1, -1), 1, colors.Color(96/255, 97/255, 91/255)),
    #     ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    #     ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.Color(0.98, 0.98, 0.98)]),
    # ])

    table_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.85, 0.85, 0.85)),  # gris suave pero visible
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 6.5),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.Color(96/255, 97/255, 91/255)),
        ('GRID', (0, 0), (-1, -1), 1, colors.Color(96/255, 97/255, 91/255)),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.Color(0.98, 0.98, 0.98)]),
    ])

    table = Table([headers] + rows, colWidths=col_widths)
    table.setStyle(table_style)
    

    # === Contenido del cuerpo ===
    elements = []
    elements.append(Spacer(1, 80))  # Espacio tras el header dibujado manualmente
    elements.append(table)
    elements.append(Spacer(1, 20))

    # === Footer dinámico ===
    meses = [
        "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
        "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
    ]

    print("Generando PDF...")
    
    fecha = orden.fecha_recepcion
    fecha_str = f"Quilca, {fecha.day} de {meses[fecha.month - 1]} de {fecha.year}"
    
    footer_data = [
        ["Datos de recepción:", ""],
    ]
    if orden.transportista_servicio:
        footer_data += [
            ["- Gestor del servicio:", orden.transportista_servicio.razon_social],
            ["- RUC Gestor del servicio:", orden.transportista_servicio.numero_doc],
        ]
    footer_data += [
        ["- Operador del servicio:", orden.transportista.razon_social],
        ["- RUC Operador del servicio:", orden.transportista.numero_doc],
        #["- Fuente de generación:", f"{servicio['direccion']} {servicio['ubicacion_geografica']}"],
        [f"GRT: {', '.join(item.guia_transportista for item in servicio_list if item.guia_transportista)}", ""],
        ["", fecha_str],
    ]

    footer_table = Table(footer_data, colWidths=[150, 400])
    # footer_table.setStyle(TableStyle([
    #     ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
    #     ('FONTSIZE', (0, 0), (-1, -1), 8),
    #     ('TEXTCOLOR', (0, 0), (-1, -1), colors.Color(96/255, 97/255, 91/255)),
    #     ('LEFTPADDING', (0, 0), (-1, -1), 0),
    #     ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    #     ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    #     ('TOPPADDING', (0, 0), (-1, -1), 2),
    #     ('ALIGN', (1, -1), (1, -1), 'RIGHT'),  # Fecha a la derecha
    # ]))
    footer_table.setStyle(TableStyle([
        # Primera columna: negrita
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        # Segunda columna: normal
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.Color(96/255, 97/255, 91/255)),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('ALIGN', (1, -1), (1, -1), 'RIGHT'),  # Fecha a la derecha
    ]))
    elements.append(footer_table)




    # === Generar PDF ===
    def on_first_page(canvas, doc):
        W, H = doc.pagesize

        # 1. Dibujar marca de agua PRIMERO (para que quede detrás del contenido)
        try:
            watermark = create_watermark_image(
                "./static/uploads/empresa/logo3.png",
                opacity=0.1,
                size=(400, 400)
            )
            # Centrar la marca de agua      445   209
            x = (W - 400) / 2
            y = (H - 250) / 2
            canvas.drawImage(watermark, x - 20, y, width=445, height=209, mask='auto')
        except Exception as e:
            print(f"Advertencia: no se pudo cargar marca de agua: {e}")

        draw_header(canvas, doc, servicio, orden)
        dibujar_footer2(canvas, doc.pagesize[0], doc.pagesize[1])

    doc.build(elements, onFirstPage=on_first_page, onLaterPages=on_first_page)

    buffer.seek(0)
    return buffer


def create_watermark_image(img_path, opacity=0.15, size=(300, 300)):
    """
    Crea una imagen lista para usar como marca de agua en ReportLab.
    
    :param img_path: Ruta a la imagen original (PNG/JPG)
    :param opacity: Opacidad entre 0.0 (transparente) y 1.0 (opaco)
    :param size: Tamaño de salida (ancho, alto)
    :return: ImageReader listo para canvas.drawImage
    """
    # Abrir y convertir a RGBA para manipular transparencia
    img = Image.open(img_path).convert("RGBA")
    
    # Redimensionar si es necesario
    img = img.resize(size, Image.Resampling.LANCZOS)
    
    # Crear una nueva imagen con fondo blanco
    background = Image.new("RGB", img.size, (255, 255, 255))
    
    # Ajustar opacidad: modificar el canal alfa
    alpha = img.split()[-1]
    alpha = ImageEnhance.Brightness(alpha).enhance(opacity)
    img.putalpha(alpha)
    
    # Pegar sobre fondo blanco (para eliminar transparencia real)
    background.paste(img, mask=img.split()[-1])
    
    # Guardar en buffer
    byte_io = io.BytesIO()
    background.save(byte_io, format='PNG')
    byte_io.seek(0)
    
    return ImageReader(byte_io)
# === Endpoint Flask ===

@bp.route("/certificado/<unique_id>")
def certificado(unique_id):
        try:
            pdf_buffer = generate_certificado_pdf(unique_id)
            return send_file(
                pdf_buffer,
                mimetype='application/pdf',
                as_attachment=True,
                download_name="certificado.pdf"
            )
        except Exception as e:
            print(f"Error generando certificado: {e}")
            #app.logger.error(f"Error generando certificado: {e}")
            return {"error": "No se pudo generar el certificado"}, 500