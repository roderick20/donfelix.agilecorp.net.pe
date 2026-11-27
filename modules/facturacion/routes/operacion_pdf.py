from flask import Flask, render_template_string, send_file, make_response
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import mm, cm
from reportlab.pdfgen import canvas
from io import BytesIO
from reportlab.lib.utils import ImageReader
from datetime import datetime
import qrcode
from PIL import Image

from modules.facturacion.models.operacion_model import Operacion
from modules.facturacion.models.operacion_detalle_model import OperacionDetalle

from .. import bp 

@bp.route('/operacion_pdf_ticket/<string:uniqueid>')
def operacion_pdf_ticket(uniqueid):
    print(uniqueid)
    operacion = Operacion.get_by_uniqueid(uniqueid)
    print(operacion['data'])
    detalle = OperacionDetalle.get_all_by_operacion_id(operacion['data'][0].id)
    print(operacion['data'][0])
    pdf = crear_ticket_pdf(operacion['data'][0], detalle['data'])
    return send_file(
        pdf,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'ticket_{TICKET_DATA["factura"]}.pdf'
    )

@bp.route('/operacion_pdf_a4/<string:uniqueid>')
def operacion_pdf_a4(uniqueid):
    """Genera un PDF A4 con formato similar al modelo ECO-MISTI"""
    operacion = Operacion.get_by_uniqueid(uniqueid)
    detalle = OperacionDetalle.get_all_by_operacion_id(operacion['data'][0].id)
    pdf = crear_factura_a4_pdf(operacion['data'][0], detalle['data'])

    serie_correlativo = f"{operacion['data'][0].serie}-{operacion['data'][0].correlativo.zfill(8)}"

    return send_file(
        pdf,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'factura_{serie_correlativo}.pdf'
    )

# Datos del ticket
TICKET_DATA = {
    'farmacia': 'FARMACIA DON FELIX',
    'propietario': 'DE GIRON GONZALES GUILLIAM PAQUITA',
    'descripcion': 'VENTA DE PRODUCTOS FARMACEUTICOS - INYECTABLES Y BAZAR',
    'direccion': 'URB. MILAGROS ZONA C CAL. COSTA RICA 515 MZ 4 LOTE 14',
    'telefono': '95591263',
    'email': 'guilliam_giron10@homail.com',
    'ruc': '10410285172',
    'factura': 'FE01-000045',
    'cliente': 'ESTACION DE SERVICIOS SANTO TOMAS DE LIMA',
    'dni_ruc': '20812410256',
    'direccion_cliente': 'av. venezuela con riva aguero s/n frente universitario San Marcos Lima San Miguel',
    'fecha': '07/12/2024 05:12 P.M.',
    'tipo_pago': 'Efectivo',

    'subtotal': 25.59,
    'igv': 4.61,
    'total': 30.20,
    'vendedor': 'Denis'
}

def crear_ticket_pdf(operacion, detalle):

    """Genera el PDF del ticket"""
    buffer = BytesIO()
    ancho = 80 * mm  # Ancho de ticket térmico
    
    # Calcular altura necesaria basada en el contenido
    altura_base = 50 * mm  # Encabezado y pie
    altura_por_producto = 6 * mm  # Altura aproximada por producto
    altura_cliente = 25 * mm  # Información del cliente
    altura_totales = 35 * mm  # Sección de totales
    altura_qr = 65 * mm  # Código QR
    
    num_productos = len(detalle)
    print(detalle[0])
    # Algunos productos ocupan 2 líneas
    # productos_largos = sum(1 for p in detalle if len(p['nombre']) > 25)
    productos_largos = sum(1 for p in detalle if len(p.nombre) > 25)


    altura_productos = (num_productos * altura_por_producto) + (productos_largos * 3 * mm)
    
    alto = altura_base + altura_cliente + altura_productos + altura_totales + altura_qr


    
    c = canvas.Canvas(buffer, pagesize=(ancho, alto))
    y = alto - 10 * mm
    margen = 5 * mm
    
    # Título
    # c.setFont("Helvetica-Bold", 12)
    # c.drawCentredString(ancho/2, y, "FARMACIA")
    # y -= 5 * mm
    # c.drawCentredString(ancho/2, y, '"Don Félix"')
    # y -= 4 * mm
    # c.setFont("Helvetica-Oblique", 8)
    # c.drawCentredString(ancho/2, y, "Atención Profesional")
    # y -= 7 * mm
    
    # Línea divisoria
    # c.line(margen, y, ancho - margen, y)
    #y -= 5 * mm
    
    # Información de la farmacia
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(ancho/2, y, TICKET_DATA['farmacia'])
    y -= 4 * mm
    
    c.setFont("Helvetica", 7)
    texto_propietario = TICKET_DATA['propietario']
    c.drawCentredString(ancho/2, y, f"DE {texto_propietario.split('DE ')[1]}")
    y -= 4 * mm
    
    c.setFont("Helvetica", 6)
    # Dividir descripción en líneas
    c.drawCentredString(ancho/2, y, "VENTA DE PRODUCTOS FARMACEUTICOS -")
    y -= 3 * mm
    c.drawCentredString(ancho/2, y, "INYECTABLES Y BAZAR")
    y -= 4 * mm
    
    # Dirección
    c.drawCentredString(ancho/2, y, "URB. MILAGROS ZONA C CAL. COSTA")
    y -= 3 * mm
    c.drawCentredString(ancho/2, y, "RICA 515 MZ 4 LOTE 14")
    y -= 4 * mm
    
    c.setFont("Helvetica-Bold", 7)
    c.drawCentredString(ancho/2, y, f"{TICKET_DATA['telefono']} - {TICKET_DATA['email']}")
    y -= 6 * mm
    
    # RUC y Factura
    c.line(margen, y, ancho - margen, y)
    y -= 5 * mm
    
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(ancho/2, y, f"R.U.C. {TICKET_DATA['ruc']}")
    y -= 5 * mm
    if operacion.tipo_comprobante == '01':
        c.drawCentredString(ancho/2, y, "Factura Electrónica")
    elif operacion.tipo_comprobante == '03':
        c.drawCentredString(ancho/2, y, "Boleta de Venta Electrónica")
    elif operacion.tipo_comprobante == '07':
        c.drawCentredString(ancho/2, y, "Boleta de Venta Electrónica")
    
    
    y -= 4 * mm
    c.drawCentredString(ancho/2, y, f"Nro. {operacion.serie}-{operacion.correlativo.zfill(6)}") #operacion
    y -= 6 * mm
    
    c.line(margen, y, ancho - margen, y)
    y -= 5 * mm
    
    # Información del cliente
    c.setFont("Helvetica", 6)
    c.drawString(margen, y, f"Cliente: {operacion.razon_social}")
    y -= 3 * mm
    #c.drawString(margen + 10*mm, y, TICKET_DATA['cliente'][30:] if len(TICKET_DATA['cliente']) > 30 else "")
    y -= 3 * mm
    
    c.drawString(margen, y, f"Dni - Ruc: {operacion.numero_doc}")
    y -= 3 * mm
    
    c.drawString(margen, y, f"Dirección: {operacion.direccion or ''}")
    y -= 3 * mm
    # c.drawString(margen + 10*mm, y, "aguero s/n frente")
    # y -= 3 * mm
    # c.drawString(margen + 10*mm, y, "universitario San Marcos")
    # y -= 3 * mm
    # c.drawString(margen + 10*mm, y, "Lima San Miguel")
    # y -= 4 * mm
    
    c.drawString(margen, y, f"Fecha Emision: {operacion.fecha_emision}")
    y -= 3 * mm
    c.drawString(margen, y, f"Tipo Pago: Efectivo")
    y -= 6 * mm
    
    # Encabezados de productos
    c.line(margen, y, ancho - margen, y)
    y -= 4 * mm
    
    c.setFont("Helvetica-Bold", 6)
    c.drawString(margen, y, "ARTICULO/PRODUCTO")
    c.drawString(ancho - 25*mm, y, "CANT PRECIO IMPORT")
    y -= 4 * mm
    
    c.line(margen, y, ancho - margen, y)
    y -= 4 * mm
    
    # Productos
    c.setFont("Helvetica", 6)
    print(detalle)
    for producto in detalle:
        # Nombre del producto (puede ocupar 2 líneas)
        if len(producto.nombre) > 25:
            c.drawString(margen, y, producto.nombre[:25])
            y -= 3 * mm
            c.drawString(margen, y, producto.nombre[25:])
        else:
            c.drawString(margen, y, producto.nombre)
        
        # Cantidad, precio, importe en la misma línea
        c.drawString(ancho - 25*mm, y, str(producto.cantidad) )
        c.drawRightString(ancho - 12*mm, y, str(f"{producto.precio:.1f}"))
        c.drawRightString(ancho - margen, y, str(f"{producto.total:.2f}"))
        y -= 4 * mm
    
    # Totales
    y -= 5 * mm
    c.line(margen, y, ancho - margen, y)
    y -= 5 * mm
    
    c.setFont("Helvetica-Bold", 7)
    c.drawString(ancho - 30*mm, y, "Total Inafecto")
    c.drawRightString(ancho - margen, y, "0")
    y -= 4 * mm
    
    c.drawString(ancho - 30*mm, y, "Subtotal")
    c.drawRightString(ancho - margen, y, f"{operacion.mto_oper_gravadas:.2f}")
    y -= 4 * mm
    
    c.drawString(ancho - 30*mm, y, "Igv 18%")
    c.drawRightString(ancho - margen, y, f"{operacion.mto_igv:.2f}")
    y -= 4 * mm
    
    c.drawString(ancho - 30*mm, y, "TOTAL S/.")
    c.drawRightString(ancho - margen, y, f"{operacion.mto_imp_venta:.2f}")
    y -= 6 * mm
    
    # Mensaje final
    c.setFont("Helvetica", 5)
    c.drawCentredString(ancho/2, y, "Gracias por tu Compra - Recomendanos con un amigo")
    y -= 3 * mm

    
    c.drawCentredString(ancho/2, y, f"VENDEDOR: Vendedor:{TICKET_DATA['vendedor']}")
    y -= 5 * mm
    
    c.setFont("Helvetica", 5)
    c.drawCentredString(ancho/2, y, "Esta es una representación impresa del comprobante electrónico")
    y -= 3 * mm
    

    
    # Código QR
    qr_buffer = generar_qr()
    c.drawImage(qr_buffer, (ancho - 20*mm)/2, y - 20*mm, width=20*mm, height=20*mm)

    c.setFont("Helvetica-Bold", 5)
    y -= 23 * mm
    c.drawCentredString(ancho/2, y, "NO SE ACEPTAN DEVOLUCIONES")
    y -= 3 * mm
    c.drawCentredString(ancho/2, y, "GRACIAS POR TU COMPRA")
    
    
    c.save()
    buffer.seek(0)
    return buffer


def generar_qr():
    """Genera código QR y retorna un ImageReader"""
    qr = qrcode.QRCode(version=1, box_size=10, border=2)
    qr_data = f"RUC: {TICKET_DATA['ruc']}\nFactura: {TICKET_DATA['factura']}\nTotal: S/. {TICKET_DATA['total']}"
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    # Convertir a PIL Image si no lo es
    if not isinstance(img, Image.Image):
        img = img.convert('RGB')

    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)

    # Retornar ImageReader que ReportLab puede usar
    return ImageReader(buffer)


def generar_qr_a4(operacion):
    """Genera código QR para factura A4"""
    qr = qrcode.QRCode(version=1, box_size=10, border=2)
    serie_correlativo = f"{operacion.serie}-{operacion.correlativo.zfill(8)}"
    qr_data = f"RUC: {TICKET_DATA['ruc']}\nComprobante: {serie_correlativo}\nTotal: S/. {operacion.mto_imp_venta:.2f}"
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    if not isinstance(img, Image.Image):
        img = img.convert('RGB')

    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)

    return ImageReader(buffer)


def dibujar_cruz_farmacia(c, x_centro, y_centro):
    """Dibuja una cruz simple tipo logo de farmacia"""
    tamano = 6 * mm
    grosor = 2 * mm
    c.rect(x_centro - grosor / 2, y_centro - tamano / 2, grosor, tamano, fill=1, stroke=0)
    c.rect(x_centro - tamano / 2, y_centro - grosor / 2, tamano, grosor, fill=1, stroke=0)


def wrap_text(c, texto, fuente, tamano, max_width):
    """Divide un texto en líneas que no excedan max_width con la fuente dada"""
    palabras = texto.split()
    lineas = []
    linea_actual = ""
    for palabra in palabras:
        prueba = f"{linea_actual} {palabra}".strip()
        if c.stringWidth(prueba, fuente, tamano) <= max_width:
            linea_actual = prueba
        else:
            if linea_actual:
                lineas.append(linea_actual)
            linea_actual = palabra
    if linea_actual:
        lineas.append(linea_actual)
    return lineas or [""]


def crear_factura_a4_pdf(operacion, detalle):
    """Genera un PDF A4 con el mismo diseño del comprobante impreso (recibo.jpeg)"""
    buffer = BytesIO()
    ancho, alto = A4  # 210mm x 297mm

    c = canvas.Canvas(buffer, pagesize=A4)

    margen = 20 * mm
    centro = ancho / 2
    y = alto - 20 * mm

    # ============= ENCABEZADO =============
    dibujar_cruz_farmacia(c, centro, y)
    y -= 10 * mm

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(centro, y, "FARMACIA")
    y -= 7 * mm
    c.setFont("Helvetica-BoldOblique", 14)
    c.drawCentredString(centro, y, '"Don Félix"')
    y -= 5 * mm
    c.setFont("Helvetica-Oblique", 9)
    c.drawCentredString(centro, y, "Atención Profesional")
    y -= 10 * mm

    c.setFont("Helvetica-Bold", 13)
    c.drawCentredString(centro, y, TICKET_DATA['farmacia'])
    y -= 6 * mm

    c.setFont("Helvetica", 9)
    propietario = TICKET_DATA['propietario']
    c.drawCentredString(centro, y, f"DE: {propietario.split('DE ')[1]}")
    y -= 6 * mm

    c.drawCentredString(centro, y, TICKET_DATA['descripcion'])
    y -= 6 * mm

    c.drawCentredString(centro, y, TICKET_DATA['direccion'])
    y -= 6 * mm

    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(centro, y, f"{TICKET_DATA['telefono']} - {TICKET_DATA['email']}")
    y -= 8 * mm

    c.setLineWidth(0.75)
    c.line(margen, y, ancho - margen, y)
    y -= 8 * mm

    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(centro, y, f"R.U.C. {TICKET_DATA['ruc']}")
    y -= 7 * mm

    tipo_doc = "Factura Electrónica"
    if operacion.tipo_comprobante == '03':
        tipo_doc = "Boleta de Venta Electrónica"
    elif operacion.tipo_comprobante == '07':
        tipo_doc = "Nota de Crédito Electrónica"

    c.drawCentredString(centro, y, tipo_doc)
    y -= 6 * mm

    c.drawCentredString(centro, y, f"Nro. {operacion.serie}-{operacion.correlativo.zfill(8)}")
    y -= 8 * mm

    c.line(margen, y, ancho - margen, y)
    y -= 8 * mm

    # ============= DATOS DEL CLIENTE =============
    label_x = margen
    value_x = margen + 32 * mm
    max_value_width = ancho - margen - value_x

    fecha_emision = operacion.fecha_emision
    try:
        fecha_emision = fecha_emision.strftime('%d/%m/%Y %H:%M:%S')
    except AttributeError:
        fecha_emision = str(fecha_emision or "")

    campos = [
        ("Cliente:", operacion.razon_social),
        ("Dni - Ruc:", operacion.numero_doc),
        ("Dirección:", operacion.direccion),
        ("Fecha Emi:", fecha_emision),
        ("Tipo Pago:", "Efectivo"),
    ]

    for label, valor in campos:
        c.setFont("Helvetica-Bold", 9)
        c.drawString(label_x, y, label)
        c.setFont("Helvetica", 9)
        lineas = wrap_text(c, str(valor or ""), "Helvetica", 9, max_value_width)
        c.drawString(value_x, y, lineas[0])
        for linea in lineas[1:]:
            y -= 4.5 * mm
            c.drawString(value_x, y, linea)
        y -= 6 * mm

    y -= 2 * mm
    c.line(margen, y, ancho - margen, y)
    y -= 8 * mm

    # ============= TABLA DE PRODUCTOS =============
    col_producto_x = margen
    col_cant_x = ancho - margen - 50 * mm
    col_precio_x = ancho - margen - 28 * mm
    col_importe_x = ancho - margen
    ancho_nombre = col_cant_x - col_producto_x - 4 * mm

    c.setFont("Helvetica-Bold", 9)
    c.drawString(col_producto_x, y, "ARTICULO / PRODUCTO")
    c.drawCentredString(col_cant_x, y, "CANT")
    c.drawRightString(col_precio_x, y, "PRECIO")
    c.drawRightString(col_importe_x, y, "IMPORT")
    y -= 3.5 * mm
    c.line(margen, y, ancho - margen, y)
    y -= 6 * mm

    c.setFont("Helvetica", 9)
    for producto in detalle:
        lineas_nombre = wrap_text(c, producto.nombre or "", "Helvetica", 9, ancho_nombre)
        c.drawString(col_producto_x, y, lineas_nombre[0])
        c.drawCentredString(col_cant_x, y, f"{float(producto.cantidad):g}")
        c.drawRightString(col_precio_x, y, f"{producto.precio:.2f}")
        c.drawRightString(col_importe_x, y, f"{producto.total:.2f}")
        y -= 4.5 * mm
        for linea in lineas_nombre[1:]:
            c.drawString(col_producto_x, y, linea)
            y -= 4.5 * mm

    y -= 1.5 * mm
    c.line(margen, y, ancho - margen, y)
    y -= 10 * mm

    # ============= QR Y TOTALES =============
    qr_size = 32 * mm
    qr_img = generar_qr_a4(operacion)
    c.drawImage(qr_img, margen, y - qr_size, width=qr_size, height=qr_size)

    totales_label_x = ancho - margen - 55 * mm
    y_tot = y
    c.setFont("Helvetica", 9)
    c.drawString(totales_label_x, y_tot, "Total Inafecto")
    c.drawRightString(ancho - margen, y_tot, "0.00")
    y_tot -= 6 * mm
    c.drawString(totales_label_x, y_tot, "Subtotal")
    c.drawRightString(ancho - margen, y_tot, f"{operacion.mto_oper_gravadas:.2f}")
    y_tot -= 6 * mm
    c.drawString(totales_label_x, y_tot, "Igv 18%")
    c.drawRightString(ancho - margen, y_tot, f"{operacion.mto_igv:.2f}")
    y_tot -= 7 * mm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(totales_label_x, y_tot, "TOTAL S/.")
    c.drawRightString(ancho - margen, y_tot, f"{operacion.mto_imp_venta:.2f}")

    y = y - qr_size - 10 * mm

    # ============= PIE DE PÁGINA =============
    c.setFont("Helvetica", 9)
    c.drawCentredString(centro, y, "¡Gracias por tu Compra! Recomiéndanos con un amigo")
    y -= 6 * mm
    c.drawCentredString(centro, y, f"VENDEDOR: {operacion.nombre or ''}")
    y -= 6 * mm

    c.setFont("Helvetica", 8)
    c.drawCentredString(centro, y, "Esta es una representación impresa del comprobante electrónico")
    y -= 8 * mm

    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(centro, y, "NO SE ACEPTAN DEVOLUCIONES")
    y -= 4 * mm
    c.drawCentredString(centro, y, "GRACIAS POR TU COMPRA")

    c.save()
    buffer.seek(0)
    return buffer
