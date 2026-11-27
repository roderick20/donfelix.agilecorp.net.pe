import os
from io import BytesIO
from datetime import datetime
from flask import send_file
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import Color, black, white, red
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import qrcode
from PIL import Image

from .. import bp

# Supón que ya tienes este modelo definido
from modules.ordenes.models.orden_model import OrdenModel

W, H = A4  # 595 x 842 puntos

class ConstanciaPDF:
    def __init__(self):
        self.buffer = BytesIO()
        self.doc = canvas.Canvas(self.buffer, pagesize=A4)
        self.y_pos = 0
        self._setup_fonts()

    def _setup_fonts(self):
        """Configurar fuentes si es necesario"""
        pass

    def draw_rounded_rect(self, x, y, width, height, radius, fill=False, stroke=True, 
                         fill_color=None, stroke_color=black):
        """Dibujar rectángulo con bordes redondeados"""
        if fill_color:
            self.doc.setFillColor(fill_color)
        self.doc.setStrokeColor(stroke_color)
        
        self.doc.roundRect(x, y, width, height, radius)
        
        if fill and stroke:
            self.doc.fillAndStroke()
        elif fill:
            self.doc.fill()
        elif stroke:
            self.doc.stroke()

    def _get_text_width(self, text, font_name="Helvetica", font_size=12):
        """Obtener ancho del texto"""
        self.doc.setFont(font_name, font_size)
        return self.doc.stringWidth(text, font_name, font_size)

    def _draw_text_wrapped(self, text, x, y, max_width, font_name="Helvetica", 
                          font_size=8, line_height=10, align="left", color=None):
        """Dibujar texto con ajuste de línea"""
        if color:
            self.doc.setFillColor(color)
        
        self.doc.setFont(font_name, font_size)
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + " " + word if current_line else word
            if self._get_text_width(test_line, font_name, font_size) <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        # Dibujar líneas
        current_y = y
        for line in lines:
            if align == "center":
                text_width = self._get_text_width(line, font_name, font_size)
                text_x = x + (max_width - text_width) / 2
            elif align == "right":
                text_width = self._get_text_width(line, font_name, font_size)
                text_x = x + max_width - text_width
            else:
                text_x = x
            
            self.doc.drawString(text_x, current_y, line)
            current_y -= line_height
        
        return current_y

    def dibujar_encabezado(self, servicio, orden):
        """Dibujar encabezado del documento"""
        # Logo
        logo_path = os.path.join(os.getcwd(), "public", "assets", "img", "ecomisti-logo.png")
        if os.path.exists(logo_path):
            self.doc.drawImage(logo_path, 20, H - 85, width=115, height=65, preserveAspectRatio=True)
        else:
            self.doc.setFillColor(red)
            self.doc.setFont("Helvetica", 10)
            self.doc.drawString(20, H - 90, "Logo no encontrado")
            self.doc.setFillColor(black)

        # Título
        if servicio.get("Metodo") == "MÉTODO DE TRATAMIENTO":
            titulo = "CONSTANCIA DE TRATAMIENTO Y\nDISPOSICIÓN FINAL"
        elif servicio.get("Metodo") == "MÉTODO DE DISPOSICIÓN FINAL":
            titulo = "CONSTANCIA DE DISPOSICIÓN FINAL"
        else:
            titulo = ""

        # Dibujar título multilínea
        self.doc.setFont("Helvetica-Bold", 12)
        self.doc.setFillColor(Color(96/255, 97/255, 91/255))  # #60615B
        title_lines = titulo.split('\n')
        y_title = H - 60
        for line in title_lines:
            self.doc.drawCentredString(W / 2, y_title, line)
            y_title -= 14

        # Registro Interno
        self.doc.setFont("Helvetica-Bold", 8)
        self.doc.drawCentredString(W / 2, H - 95, "Registro Interno N° 00002")

        # Marco derecho
        self.draw_rounded_rect(
            390, H - 75, 185, 55, 8,
            fill=True,
            stroke=True,
            fill_color=Color(248/255, 249/255, 250/255),  # #f8f9fa
            stroke_color=Color(44/255, 90/255, 160/255)   # #2c5aa0
        )

        # Textos en marco derecho
        self.doc.setFillColor(Color(96/255, 97/255, 91/255))
        regs = [
            "R.D N° 00699-2024-MINAM/VMGA/DGGRS",
            "CR.D. N° 01056-2024-MINAM/VMGA/DGGRS",
            "EO-RS-00222-2024-MINAM/VMGA/DGGRS",
            "Licencia de Funcionamiento N° 011-2022-MDQ-GAT"
        ]
        y_reg = H - 65
        for reg in regs:
            self.doc.setFont("Helvetica-Bold", 7)
            self.doc.drawString(400, y_reg, reg)
            y_reg -= 10

        # Línea divisoria
        self.doc.setStrokeColor(Color(91/255, 155/255, 212/255))
        self.doc.setLineWidth(5)
        self.doc.line(20, H - 100, W - 20, H - 100)

        # Datos del certificado
        cert_text = f"CDF-{servicio['ConstanciaNumero']}-2025\nOTORGADO A:\n{servicio['Personeria']}\nRUC: {servicio['NroIdentidad']}"
        self.doc.setFont("Helvetica-Bold", 8)
        cert_lines = cert_text.split('\n')
        y_cert = H - 130
        for line in cert_lines:
            self.doc.drawCentredString(W / 2, y_cert, line)
            y_cert -= 12

        # Texto de constancia
        if (servicio.get("Metodo") == "MÉTODO DE TRATAMIENTO" and 
            servicio.get("Tratamiento") == "ESTABILIZACIÓN BIOLÓGICA"):
            texto_constancia = (
                "En cumplimiento del D.S. Nº 001-2022-MINAM, Artículo 87.- registro Autoritativo de empresas "
                "operadoras de residuos sólidos y el Artículo 116.- Instalaciones del relleno de seguridad, "
                "administramos la infraestructura de tratamiento y disposición final de residuos no peligrosos "
                "de la gestión no municipal, denominada Relleno de Seguridad Pampa Dorada, realizando los "
                "procesos de tratamiento por estabilización y solidificación; damos constancia de:"
            )
        else:
            texto_constancia = (
                "En cumplimiento del D.S. Nº 001-2022-MINAM, Artículo 87.- registro Autoritativo de empresas "
                "operadoras de residuos sólidos y el Artículo 116.- Instalaciones del relleno de seguridad, "
                "administramos la infraestructura de tratamiento y disposición final de residuos no peligrosos "
                "de la gestión no municipal, denominada Relleno de Seguridad Pampa Dorada, por lo tanto; damos constancia de:"
            )

        self._draw_text_wrapped(
            texto_constancia, 20, H - 180, 550,
            font_name="Helvetica", font_size=8, line_height=12,
            align="justify", color=Color(96/255, 97/255, 91/255)
        )

    def dibujar_items(self, servicio, table):
        """Dibujar tabla de items"""
        start_x = 20
        padding = 5
        current_y = H - 220  # Ajustado para posición en página
        start_y = current_y

        # Encabezado de tabla
        self.doc.setFillColor(Color(0.9, 0.9, 0.9))
        self.doc.rect(start_x, current_y, 560, 15, fill=1, stroke=0)
        
        self.doc.setFillColor(white)
        self.doc.setFont("Helvetica-Bold", 6.5)
        
        x_pos = start_x
        for i, header in enumerate(table["headers"]):
            col_width = table["colWidths"][i]
            # Centrar texto en columna
            text_width = self._get_text_width(header, "Helvetica-Bold", 6.5)
            text_x = x_pos + padding + (col_width - 2 * padding - text_width) / 2
            self.doc.drawString(text_x, current_y + padding + 2, header)
            x_pos += col_width

        current_y -= 15  # Mover hacia abajo (coordenadas Y decrecen hacia abajo)

        # Filas de datos
        row_y_positions = [start_y, current_y]

        self.doc.setFont("Helvetica", 6.5)
        self.doc.setFillColor(Color(96/255, 97/255, 91/255))

        for row in table["rows"]:
            # Calcular altura máxima de la fila
            max_height = 0
            cell_heights = []
            
            for i, cell in enumerate(row):
                cell_str = str(cell) if cell is not None else ""
                col_width = table["colWidths"][i] - 2 * padding
                # Estimar altura del texto
                words = cell_str.split()
                lines = 1
                current_line = ""
                for word in words:
                    test_line = current_line + " " + word if current_line else word
                    if self._get_text_width(test_line, "Helvetica", 6.5) <= col_width:
                        current_line = test_line
                    else:
                        lines += 1
                        current_line = word
                cell_height = lines * 8  # Aproximación
                cell_heights.append(cell_height)
                if cell_height > max_height:
                    max_height = cell_height
            
            actual_row_height = max_height + 2 * padding
            
            # Dibujar celdas
            x_pos = start_x
            for i, cell in enumerate(row):
                cell_str = str(cell) if cell is not None else ""
                col_width = table["colWidths"][i]
                
                # Dibujar texto con ajuste
                self._draw_text_wrapped(
                    cell_str, x_pos + padding, current_y - padding, 
                    col_width - 2 * padding,
                    font_name="Helvetica", font_size=6.5, line_height=8,
                    align="center", color=Color(96/255, 97/255, 91/255)
                )
                
                x_pos += col_width
            
            current_y -= actual_row_height
            row_y_positions.append(current_y)

        self.y_pos = current_y

        # Dibujar bordes
        self.doc.setStrokeColor(Color(96/255, 97/255, 91/255))
        self.doc.setLineWidth(1)

        # Líneas verticales
        x = start_x
        for width in table["colWidths"]:
            self.doc.line(x, start_y, x, current_y)
            x += width
        self.doc.line(x, start_y, x, current_y)  # Última línea

        # Líneas horizontales
        for y_pos in row_y_positions:
            self.doc.line(start_x, y_pos, x, y_pos)

    def dibujar_footer(self, servicio, orden):
        """Dibujar footer principal"""
        y_footer = self.y_pos - 20

        self.doc.setFillColor(Color(96/255, 97/255, 91/255))
        self.doc.setFont("Helvetica-Bold", 8)
        self.doc.drawString(20, y_footer, "Datos de recepción:")

        if orden.get("TransportistaServicioName"):
            y_footer -= 10
            self.doc.drawString(25, y_footer, "- Gestor del servicio:")
            self.doc.drawString(145, y_footer, orden["TransportistaServicioName"])

            y_footer -= 10
            self.doc.drawString(25, y_footer, "- RUC Gestor del servicio:")
            self.doc.drawString(145, y_footer, orden["TransportistaServicioRuc"])

        y_footer -= 10
        self.doc.drawString(25, y_footer, "- Operador del servicio:")
        self.doc.drawString(145, y_footer, orden["TransportistaName"])

        y_footer -= 10
        self.doc.drawString(25, y_footer, "- RUC Operador del servicio:")
        self.doc.drawString(145, y_footer, orden["TransportistaRuc"])

        y_footer -= 10
        self.doc.drawString(25, y_footer, "- Fuente de generación:")
        ubicacion = f"{servicio[0]['Direccion']} {servicio[0]['UbicacionGeografica']}"
        self.doc.drawString(145, y_footer, ubicacion)

        y_footer -= 10
        grt_list = [item.get("GuiaTransportista", "") for item in servicio if item.get("GuiaTransportista")]
        grt_text = f"GRT: {', '.join(grt_list)}"
        self.doc.drawString(20, y_footer, grt_text)

        # Fecha
        fecha = datetime.strptime(orden["FechaRecepcion"], "%Y-%m-%d")
        meses = [
            "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
            "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
        ]
        fecha_str = f"Quilca, {fecha.day} de {meses[fecha.month - 1]} de {fecha.year}"
        
        y_footer -= 20
        self.doc.drawRightString(W - 45, y_footer, fecha_str)

    def dibujar_footer2(self):
        """Dibujar footer inferior"""
        footer_height = 25
        page_bottom = 50  # Margen inferior
        y = page_bottom + footer_height

        # Línea divisoria
        self.doc.setStrokeColor(black)
        self.doc.setLineWidth(1)
        self.doc.line(40, y + 5, W - 40, y + 5)

        y += 10

        # Texto principal del footer
        self.doc.setFillColor(Color(96/255, 97/255, 91/255))
        self.doc.setFont("Helvetica-Bold", 8)
        
        line1 = "INFRAESTRUCTURA DE TRATAMIENTO Y DISPOSICIÓN FINAL DE RESIDUOS PELIGROSOS Y NO PELIGROSOS DE LA GESTIÓN NO"
        line2 = "MUNICIPAL ZONA 3, SECTOR PAMPA DORADA, DISTRITO DE QUILCA, PROVINCIA DE CAMANA, DEPARTAMENTO DE AREQUIPA"
        
        self.doc.drawCentredString(W / 2, y, line1)
        y -= 12
        self.doc.drawCentredString(W / 2, y, line2)

        y -= 12

        # Contactos
        contact_text = "Contactos: cel. 998801657 / 974783958 E-mail: "
        email = "comercial@ecomistisac.com"
        
        # Calcular posición centrada
        total_text = contact_text + email
        total_width = self._get_text_width(total_text, "Helvetica", 8)
        x_start = (W - total_width) / 2
        
        # Dibujar texto gris
        self.doc.setFillColor(Color(96/255, 97/255, 91/255))
        self.doc.drawString(x_start, y, contact_text)
        
        # Dibujar email azul (sin enlace real en PDF estático)
        self.doc.setFillColor(Color(0, 0, 1))  # Azul
        email_x = x_start + self._get_text_width(contact_text, "Helvetica", 8)
        self.doc.drawString(email_x, y, email)
        
        self.doc.setFillColor(black)

    def agregar_qr(self, contenido, x, y=None, size=100, margin=2, color="#263238"):
        """Agregar código QR al PDF"""
        if y is None:
            y = self.y_pos - 20
        
        try:
            # Generar QR
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_H,
                box_size=10,
                border=margin
            )
            qr.add_data(contenido)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color=color, back_color="white")
            
            # Guardar en buffer
            qr_buffer = BytesIO()
            img.save(qr_buffer, format="PNG")
            qr_buffer.seek(0)
            
            # Agregar al PDF
            self.doc.drawImage(ImageReader(qr_buffer), x, y, width=size*0.75, height=size*0.75)
            
        except Exception as e:
            print(f"Error al generar QR: {e}")
            self.doc.setFillColor(red)
            self.doc.setFont("Helvetica", 8)
            self.doc.drawString(x, y - 10, "Error al generar QR")
            self.doc.setFillColor(black)

    def generar_pdf(self, filename="constancia.pdf"):
        """Generar y devolver el PDF"""
        self.doc.save()
        self.buffer.seek(0)
        return send_file(
            self.buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )

# === Endpoint Flask ===

@bp.route("/constancia/<unique_id>")
def constancia(unique_id):
        try:
            servicio_list = OrdenModel.get_ordenservice_by_uniqueid(unique_id)
            if not servicio_list:
                return {"error": "Servicio no encontrado"}, 404
                
            servicio = servicio_list[0]
            orden =OrdenModel.get_orden_by_id(servicio["orden_id"])
            
            constancia_pdf = ConstanciaPDF()
            constancia_pdf.dibujar_encabezado(servicio, orden)
            
            # Preparar tabla
            if servicio.get("Volumen"):
                headers = [
                    "Guía Remitente", "Residuo", "Tipo o Código", 
                    "Método de tratamiento", "Ticket de Peso", "Peso (kg)", "Volumen"
                ]
                rows = [
                    [
                        item.get("guia_remision", ""),
                        (item.get("descripcion") or "").upper(),
                        (item.get("codigo") or "").upper(),
                        item.get("tratamiento", ""),
                        f"{item.get('ticket', '')}-{item.get('item', '')}",
                        item.get("peso", ""),
                        item.get("volumen", "")
                    ]
                    for item in servicio_list
                ]
                col_widths = [70, 80, 120, 120, 70, 50, 50]
            else:
                headers = [
                    "Guía Remitente", "Residuo", "Tipo o Código", 
                    "Método de tratamiento", "Ticket de Peso", "Peso (kg)"
                ]
                rows = [
                    [
                        item.get("guia_remision", ""),
                        (item.get("descripcion") or "").upper(),
                        (item.get("codigo") or "").upper(),
                        item.get("tratamiento", ""),
                        f"{item.get('ticket', '')}-{item.get('item', '')}",
                        item.get("peso", "")
                    ]
                    for item in servicio_list
                ]
                col_widths = [70, 150, 120, 120, 60, 40]
            
            table = {
                "headers": headers,
                "rows": rows,
                "colWidths": col_widths
            }
            
            constancia_pdf.dibujar_items(servicio, table)
            constancia_pdf.dibujar_footer(servicio_list, orden)
            constancia_pdf.dibujar_footer2()
            
            # Opcional: agregar QR
            # qr_content = f"CDF-{servicio['ConstanciaNumero']}-2025"
            # constancia_pdf.agregar_qr(qr_content, 450, constancia_pdf.y_pos - 50)
            
            return constancia_pdf.generar_pdf(f"constancia_{unique_id}.pdf")
            
        except Exception as e:
            app.logger.error(f"Error generando constancia: {e}")
            return {"error": "No se pudo generar la constancia"}, 500