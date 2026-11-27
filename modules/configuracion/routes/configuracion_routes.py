from flask import render_template, request, redirect, url_for, flash, send_from_directory
from werkzeug.utils import secure_filename
import os

from modules.configuracion.models.empresa_configuracion_model import EmpresaConfiguracionModel

from .. import bp

# Configuración de uploads
UPLOAD_FOLDER = 'static/uploads/empresa'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'ico', 'svg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@bp.route('/')
def configuracion_index():
    """Lista todas las configuraciones agrupadas"""
    result = EmpresaConfiguracionModel.get_all()
    grupos_result = EmpresaConfiguracionModel.get_grupos()

    if result['success']:
        # Agrupar configuraciones por grupo
        configs_by_grupo = {}
        for config in result['data']:
            grupo = config['grupo'] or 'general'
            if grupo not in configs_by_grupo:
                configs_by_grupo[grupo] = []
            configs_by_grupo[grupo].append(config)

        return render_template('/configuracion/index.html',
                             configs_by_grupo=configs_by_grupo,
                             grupos=grupos_result['data'] if grupos_result['success'] else [])
    else:
        return render_template('error.html', error=result['error'])

@bp.route('/editar', methods=['GET', 'POST'])
def configuracion_editar():
    """Edita todas las configuraciones en una sola página"""
    if request.method == 'POST':
        try:
            # Procesar todos los campos del formulario
            for key, value in request.form.items():
                if key.startswith('config_'):
                    config_id = key.replace('config_', '')
                    # Actualizar el valor
                    config_result = EmpresaConfiguracionModel.get_by_id(config_id)
                    if config_result['success']:
                        config = config_result['data']
                        # Actualizar solo el valor, manteniendo el resto
                        update_data = {
                            'id': config_id,
                            'clave': config['clave'],
                            'valor': value,
                            'tipo': config['tipo'],
                            'descripcion': config['descripcion'],
                            'grupo': config['grupo'],
                            'orden': config['orden'],
                            'requerido': config['requerido']
                        }
                        EmpresaConfiguracionModel.update(update_data)

            # Procesar archivos de imagen
            if request.files:
                upload_path = os.path.join(os.getcwd(), UPLOAD_FOLDER)
                os.makedirs(upload_path, exist_ok=True)

                for file_key in request.files:
                    if file_key.startswith('file_'):
                        config_id = file_key.replace('file_', '')
                        file = request.files[file_key]

                        if file and file.filename and allowed_file(file.filename):
                            filename = secure_filename(file.filename)
                            # Agregar timestamp para evitar colisiones
                            name, ext = os.path.splitext(filename)
                            filename = f"{name}_{config_id}{ext}"

                            file_path = os.path.join(upload_path, filename)
                            file.save(file_path)

                            # Actualizar la ruta en la configuración
                            relative_path = f"uploads/empresa/{filename}"
                            config_result = EmpresaConfiguracionModel.get_by_id(config_id)
                            if config_result['success']:
                                config = config_result['data']
                                update_data = {
                                    'id': config_id,
                                    'clave': config['clave'],
                                    'valor': relative_path,
                                    'tipo': config['tipo'],
                                    'descripcion': config['descripcion'],
                                    'grupo': config['grupo'],
                                    'orden': config['orden'],
                                    'requerido': config['requerido']
                                }
                                EmpresaConfiguracionModel.update(update_data)

            flash('Configuración actualizada correctamente', 'success')
            return redirect(url_for('configuracion.configuracion_index'))

        except Exception as error:
            flash(f'Error: {str(error)}', 'error')
            return redirect(url_for('configuracion.configuracion_editar'))

    # GET - Mostrar formulario
    result = EmpresaConfiguracionModel.get_all()
    grupos_result = EmpresaConfiguracionModel.get_grupos()

    if result['success']:
        # Agrupar configuraciones por grupo
        configs_by_grupo = {}
        for config in result['data']:
            grupo = config['grupo'] or 'general'
            if grupo not in configs_by_grupo:
                configs_by_grupo[grupo] = []
            configs_by_grupo[grupo].append(config)

        return render_template('/configuracion/editar.html',
                             configs_by_grupo=configs_by_grupo,
                             grupos=grupos_result['data'] if grupos_result['success'] else [])
    else:
        flash(result['error'], 'error')
        return redirect(url_for('configuracion.configuracion_index'))

@bp.route('/create', methods=['GET', 'POST'])
def configuracion_create():
    """Crea una nueva configuración"""
    if request.method == 'POST':
        try:
            result = EmpresaConfiguracionModel.create(request.form)
            if result['success']:
                flash('Configuración agregada correctamente', 'success')
                return redirect(url_for('configuracion.configuracion_index'))
            else:
                flash(result['error'], 'error')
        except Exception as error:
            flash(f'Error: {str(error)}', 'error')

    grupos_result = EmpresaConfiguracionModel.get_grupos()
    return render_template('/configuracion/create.html',
                         grupos=grupos_result['data'] if grupos_result['success'] else [])

@bp.route('/update/<int:id>', methods=['GET', 'POST'])
def configuracion_update(id):
    """Actualiza una configuración individual"""
    if request.method == 'POST':
        try:
            result = EmpresaConfiguracionModel.update(request.form)
            if result['success']:
                flash('Configuración actualizada correctamente', 'success')
                return redirect(url_for('configuracion.configuracion_index'))
            else:
                flash(result['error'], 'error')
        except Exception as error:
            flash(f'Error: {str(error)}', 'error')

    config = EmpresaConfiguracionModel.get_by_id(id)
    grupos_result = EmpresaConfiguracionModel.get_grupos()

    if config['success']:
        return render_template('/configuracion/update.html',
                             config=config['data'],
                             grupos=grupos_result['data'] if grupos_result['success'] else [])
    else:
        flash(config['error'], 'error')
        return redirect(url_for('configuracion.configuracion_index'))

@bp.route('/delete/<int:id>', methods=['POST'])
def configuracion_delete(id):
    """Elimina una configuración"""
    try:
        result = EmpresaConfiguracionModel.delete(id)
        if result['success']:
            flash('Configuración eliminada correctamente', 'success')
        else:
            flash(result['error'], 'error')
    except Exception as error:
        flash(f'Error: {str(error)}', 'error')
    return redirect(url_for('configuracion.configuracion_index'))
