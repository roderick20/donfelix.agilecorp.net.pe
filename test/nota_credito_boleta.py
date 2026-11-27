import requests
import base64
from datetime import datetime

# Configuración de la API Lycet
LYCET_API_URL = 'http://lycet2.agilecorp.net.pe/api/v1/note/send?token=123456'


def save_file(filename, content, encoding='utf-8'):
    """Guarda un archivo en el sistema"""
    try:
        if encoding == 'base64':
            with open(filename, 'wb') as f:
                f.write(base64.b64decode(content))
        else:
            with open(filename, 'w', encoding=encoding) as f:
                f.write(content)
        return True
    except Exception as e:
        print(f"Error al guardar archivo: {str(e)}")
        return False

def send_invoice(invoice_data):
    """Envía la factura a la API de Greenter"""
    headers = {
        'Content-Type': 'application/json; charset=utf-8',
        'Accept': 'application/json'
    }
    
    try:
        response = requests.post(LYCET_API_URL, json=invoice_data, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error en la petición: {str(e)}")
        raise

def create_invoice():
    """Endpoint para enviar factura"""
    try:
        # Datos de ejemplo (puedes recibir estos datos del request)
        invoice = {
            'ublVersion': '2.1',
            #'tipoOperacion': '0101',  # Venta - Catalogo.51
            'tipoDoc': '07',  # nota credito - Catalogo.01
            'serie': 'B003',
            'tipDocAfectado': '03',
            'numDocfectado': 'B003-3', # Factura: Serie-Correlativo
            'codMotivo': '01', # // Catalogo. 09
            'desMotivo' :'ANULACION DE LA OPERACION',

            'correlativo': '3',
            'fechaEmision': '2025-10-21T12:50:00-05:00',
            'tipoMoneda': 'PEN',
            #'formaPago': {
            #    'tipo': 'Contado'
            #},
            'company': {
                'ruc': '20539570219',
                'razonSocial': 'LYCET COMPANY SAC',
                'nombreComercial': 'LYCET',
                'address': {
                    'ubigueo': '150101',
                    'departamento': 'LIMA',
                    'provincia': 'LIMA',
                    'distrito': 'LIMA',
                    'urbanizacion': '-',
                    'direccion': 'AV ITALIA',
                    'codigoPais': 'PE',
                }
            },
            'client': {
                'tipoDoc': '6',  # RUC - Catalogo.06
                'numDoc': '20170072465',
                'rznSocial': 'COMPANY SAC'
            },
            'mtoOperGravadas': 100,
            'mtoIGV': 18,
            'totalImpuestos': 18,
            'valorVenta': 100,
            'subTotal': 118,
            'mtoImpVenta': 118,
            'details': [
                {
                    'unidad': 'NIU',  # Unidades - Catalogo.03
                    'cantidad': 1,
                    'codProducto': 'P001',
                    'descripcion': 'PRODUCTO 1',
                    'mtoValorUnitario': 100,
                    'mtoBaseIgv': 100,
                    'porcentajeIgv': 18,
                    'igv': 18,
                    'tipAfeIgv': '10',  # Gravado Operación Onerosa - Catalogo.07
                    'totalImpuestos': 18,
                    'mtoPrecioUnitario': 118,
                    'mtoValorVenta': 100
                }
            ],
            'legends': [
                {
                    'code': '1000',
                    'value': 'SON CIENTO DIECIOCHO CON 00/100 SOLES'
                }
            ]
        }
        
        # Si quieres recibir datos del cliente, descomenta:
        # invoice = request.get_json()
        
        # Enviar factura
        bill_result = send_invoice(invoice)
        
        # Guardar XML
        xml_filename = f"{invoice['company']['ruc']}-{invoice['tipoDoc']}-{invoice['serie']}-{invoice['correlativo']}.xml"
        print(f'Guardando XML en {xml_filename}')
        save_file(xml_filename, bill_result['xml'])
        
        print(f"Valor Resumen (Hash): {bill_result['hash']}")
        
        # Verificar respuesta de SUNAT
        sunat_response = bill_result['sunatResponse']
        
        if not sunat_response['success']:
            error_message = sunat_response['error']
            print(error_message)
            return
            # return jsonify({
            #     'success': False,
            #     'error': error_message
            # }), 400
        
        # Guardar CDR
        cdr_filename = f"R-{invoice['company']['ruc']}-{invoice['tipoDoc']}-{invoice['serie']}-{invoice['correlativo']}.zip"
        print(f'Guardando CDR en {cdr_filename}')
        save_file(cdr_filename, sunat_response['cdrZip'], 'base64')
        
        # Procesar respuesta CDR
        cdr_result = sunat_response['cdrResponse']
        codigo_cdr = int(cdr_result['code'])
        
        status = ''
        if codigo_cdr == 0:
            status = 'ACEPTADA'
            print('ESTADO: ACEPTADA')
            if len(cdr_result.get('notes', [])) > 0:
                print('CON OBSERVACIONES:')
                print(cdr_result['notes'])
        else:
            status = 'RECHAZADA'
            print('ESTADO: RECHAZADA')
        
        print(f"RESULTADO DESCRIPCION SUNAT: {cdr_result['description']}")
        
        # return jsonify({
        #     'success': True,
        #     'status': status,
        #     'hash': bill_result['hash'],
        #     'xml_filename': xml_filename,
        #     'cdr_filename': cdr_filename,
        #     'cdr_code': codigo_cdr,
        #     'cdr_description': cdr_result['description'],
        #     'notes': cdr_result.get('notes', [])
        # }), 200
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Ejemplo de uso
if __name__ == "__main__":
    create_invoice()