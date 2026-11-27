# routes/categorias.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session, send_file
from werkzeug.utils import secure_filename
import os
from datetime import datetime, date
from decimal import Decimal
from typing import Any, List, Union

from modules.db.orden_unidad_repository import OrdenProductoRepository
from modules.db.orden_repository import OrdenRepository
from modules.db.models import db, Orden, Personeria, OrdenServicio

from modules.ordenes.models.orden_model import OrdenModel
from modules.db.ticket_repository import TicketModel
from datetime import date

from modules.db.producto_repository import ProductoRepository
#task_bp = Blueprint('task', __name__)

from .. import bp

# Configuración para archivos
UPLOAD_FOLDER = 'uploads/orden_servicio_files'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'xls', 'xlsx', 'jpg', 'jpeg', 'png'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS 

@bp.route('/orden')
def orden_index():
    return render_template('/ordenes/orden/index2.html')

@bp.route('/getdatatable', methods=['POST'])
def orden_get_table():
    if request.method == 'POST':
        try:
            result = OrdenRepository.get_table(request.form)
            return jsonify(result)             
        except Exception as error:
            print(error)

@bp.route('/getordenservices/<string:uniqueid>', methods=['GET'])
def orden_getordenservices(uniqueid):   
    try:
        result = OrdenRepository.get_ordenservice_by_ordern_uniqueid(uniqueid)
        return jsonify(result)     

    except Exception as error:
        print(error)

@bp.route('/addservice', methods=['POST'])
def orden_addservice():
    try:
        result = OrdenModel.addservice(request.form)

        return jsonify(result)             
    except Exception as error:
        print(error)

@bp.route('/adddireccion', methods=['POST'])
def orden_adddireccion():
    try:
        result = OrdenModel.addDireccion(request.form)

        return jsonify(result)             
    except Exception as error:
        print(error)

@bp.route('/getdirecciones', methods=['POST'])
def orden_get_direcciones():   
    cliente_id = request.form.get('clienteId')
    try:
        result = OrdenModel.get_direccion_personeria_id(cliente_id)
        return jsonify(result)             
    except Exception as error:
        print(error)

@bp.route('/delete/<string:ordenUniqueId>/<string:servicioUniqueId>', methods=['GET'])
def orden_servicio_delete(ordenUniqueId,servicioUniqueId):  
    OrdenModel.servicio_delete(servicioUniqueId)
    return redirect(url_for('orden.orden_update', uniqueid=ordenUniqueId))

@bp.route('/delete/<string:ordenUniqueId>', methods=['POST'])
def orden_delete(ordenUniqueId):  
    OrdenModel.delete(ordenUniqueId)
    return redirect(url_for('orden.orden_list'))

@bp.route('/create', methods=['GET', 'POST'])
def orden_create():  
    if request.method == 'POST':  
        result = OrdenModel.create(request.form)
        return redirect(url_for('.orden_list'))
    #placas = OrdenModel.get_placa_personeria_id(session.get('user_id'))
    return render_template('/ordenes/orden/create.html')#, placas = placas)

@bp.route('/enviar/<string:uniqueid>', methods=['POST'])
def orden_enviar(uniqueid):  
    result = OrdenModel.enviar(uniqueid)
    return redirect(url_for('.orden_list'))

@bp.route('/update_ticket/<string:uniqueid>', methods=['GET', 'POST'])
def orden_update_ticket(uniqueid):  
    if request.method == 'POST':  
        try:
            ticket_nro = request.form.get('ticket', '').strip()
            uniqueid_form = request.form.get('uniqueid', '').strip()
            
            ticket = TicketModel.get_ticket(ticket_nro)
            print(ticket[0].Fechai)

            OrdenModel.update_ticket_to_orden(ticket[0], uniqueid_form)
            return redirect(url_for('.orden_update2', uniqueid = uniqueid_form))
        except Exception as error:
            print(error)

    return render_template('/ordenes/orden/update_ticket.html', uniqueid = uniqueid)

@bp.route('/cerrar_addproducto', methods=[ 'POST'])
def orden_cerrar_addproducto():  
    if request.method == 'POST':  
        try:
            print(request.form)
            data = OrdenModel.cerrar_addproducto(request.form)
            return data
        except Exception as error:
            print(error)

@bp.route('/cerrar_deleteproducto', methods=[ 'POST'])
def orden_cerrar_deleteproducto():  
    if request.method == 'POST':  
        try:
            print(request.form)
            OrdenModel.cerrar_deleteproducto(request.form)
            return "ok"
        except Exception as error:
            print(error)


@bp.route('/update2/<string:uniqueid>', methods=['GET', 'POST'])
def orden_update2(uniqueid):  
    orden = OrdenRepository.get_orden_by_uniqueid(uniqueid)    
    return render_template('/ordenes/orden/update2.html', orden = orden)

@bp.route('/cerrar2/<string:uniqueid>', methods=['GET', 'POST'])
def orden_cerrar2(uniqueid):  
    orden = OrdenRepository.get_orden_by_uniqueid(uniqueid)   
    productos = ProductoRepository.get_all()
    print(orden.id)
    orden_productos = OrdenProductoRepository.get_by_orden_id(orden.id)
    print(orden_productos)
    return render_template('/ordenes/orden/cerrar2.html', orden = orden, productos = productos, orden_productos = orden_productos)

@bp.route('/detail/<string:uniqueid>', methods=['GET', 'POST'])
def orden_detail(uniqueid):  

    orden = OrdenRepository.get_orden_by_uniqueid(uniqueid)
    
    #ubicaciones = OrdenModel.get_ubicacion()
    return render_template('/ordenes/orden/detail.html', orden = orden)#, ubicaciones = ubicaciones['data'])

@bp.route('/searchclient')
def search_client():
    search_term = request.args.get('q', '')

    # Llamar al método estático (ajustado más abajo)
    result = OrdenModel.searchPersoneria(search_term)

    # Convertir resultados a formato esperado por Select2 o similar
    results = [
        {
            'id': row['PersoneriaID'],
            'text': row['Personeria']
        }
        for row in result
    ]

    return jsonify({
        'results': results,
        'pagination': {'more': False}
    })

# ============= RUTAS PARA MANEJO DE ARCHIVOS =============

@bp.route('/getfiles/<string:ordenServicioId>', methods=['GET'])
def get_files(ordenServicioId):
    try:
        result = OrdenModel.get_files_by_orden_servicio(ordenServicioId)
        return jsonify(result)
    except Exception as error:
        print(error)
        return jsonify({"success": False, "error": str(error)})

@bp.route('/uploadfile', methods=['POST'])
def upload_file():
    try:
        # Validar que venga un archivo
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "No se envió ningún archivo"})

        file = request.files['file']
        orden_servicio_id = request.form.get('orden_servicio_id')

        if file.filename == '':
            return jsonify({"success": False, "error": "No se seleccionó ningún archivo"})

        if not orden_servicio_id:
            return jsonify({"success": False, "error": "ID de orden de servicio requerido"})

        # Validar extensión
        if not allowed_file(file.filename):
            return jsonify({"success": False, "error": "Formato de archivo no permitido"})

        # Crear directorio si no existe
        if not os.path.exists(UPLOAD_FOLDER):
            os.makedirs(UPLOAD_FOLDER)

        # Generar nombre único para el archivo
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = secure_filename(file.filename)
        unique_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(UPLOAD_FOLDER, unique_filename)

        # Guardar archivo
        file.save(filepath)

        # Guardar en BD
        result = OrdenModel.save_file(orden_servicio_id, filename, filepath)

        if result['success']:
            return jsonify({"success": True, "message": "Archivo subido correctamente"})
        else:
            # Si falla la BD, eliminar archivo físico
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({"success": False, "error": result.get('error', 'Error al guardar en BD')})

    except Exception as error:
        print(error)
        return jsonify({"success": False, "error": str(error)})

@bp.route('/downloadfile/<string:fileUniqueId>', methods=['GET'])
def download_file(fileUniqueId):
    try:
        file_info = OrdenModel.get_file_by_uniqueid(fileUniqueId)

        if not file_info['success']:
            flash('Archivo no encontrado', 'error')
            return redirect(request.referrer or url_for('orden.orden_list'))

        file_data = file_info['data']
        filepath = file_data['ruta']

        if not os.path.exists(filepath):
            flash('El archivo físico no existe', 'error')
            return redirect(request.referrer or url_for('orden.orden_list'))

        return send_file(filepath, as_attachment=True, download_name=file_data['archivo_nombre'])

    except Exception as error:
        print(error)
        flash('Error al descargar el archivo', 'error')
        return redirect(request.referrer or url_for('orden.orden_list'))

@bp.route('/deletefile/<string:fileUniqueId>', methods=['POST'])
def delete_file(fileUniqueId):
    try:
        # Obtener info del archivo antes de eliminar
        file_info = OrdenModel.get_file_by_uniqueid(fileUniqueId)

        if file_info['success']:
            filepath = file_info['data']['ruta']

            # Eliminar de BD
            result = OrdenModel.delete_file(fileUniqueId)

            if result['success']:
                # Eliminar archivo físico
                if os.path.exists(filepath):
                    os.remove(filepath)
                return jsonify({"success": True, "message": "Archivo eliminado correctamente"})
            else:
                return jsonify({"success": False, "error": result.get('error', 'Error al eliminar de BD')})
        else:
            return jsonify({"success": False, "error": "Archivo no encontrado"})

    except Exception as error:
        print(error)
        return jsonify({"success": False, "error": str(error)})

# ============= RUTA PARA IMPORTAR EXCEL =============

@bp.route('/importexcel', methods=['POST'])
def import_excel():
    try:
        data = request.get_json()
        orden_uniqueid = data.get('orden_uniqueid')
        excel_data = data.get('data', [])

        if not orden_uniqueid:
            return jsonify({"success": False, "error": "ID de orden requerido"})

        if not excel_data or len(excel_data) == 0:
            return jsonify({"success": False, "error": "No hay datos para importar"})

        # Procesar la importación
        result = OrdenModel.import_excel_data(orden_uniqueid, excel_data)

        return jsonify(result)

    except Exception as error:
        print(error)
        return jsonify({"success": False, "error": str(error)})


# @bp.route('/task/update/<string:uniqueid>', methods=['GET', 'POST'])
# def task_update(uniqueid):    
#     if request.method == 'POST':
#         try:
#             result = TareaModel.update(request.form)
#             return redirect(url_for('task.task_index'))
#         except Exception as error:
#             print(error)
#     tarea = TareaModel.get_by_uniqueid(uniqueid)
#     if tarea['success']:
#         return render_template('/task/tarea/update.html', tarea = tarea['data'])
#     else:
#         return render_template('error.html', error = result['error'])
    
# @bp.route('/task/update_estado', methods=['POST'])
# def task_update_estado():    
#     try:
#         result = TareaModel.update_estado(request.form)
#         return redirect(url_for('task.task_index'))
#     except Exception as error:
#         print(error)

# @bp.route('/producto/delete/<string:uniqueid>', methods=['POST'])
# def task_delete(uniqueid):
#     if request.method == 'POST':
#         try:
#             result = TareaModel.delete(uniqueid)
#             flash('Producto eliminado', 'success')
#             return redirect(url_for('task.task_index'))
#         except Exception as error:
#             flash('Error: ' + error, 'error')
#             return redirect(url_for('task.task_index'))