# routes/categorias.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify

from modules.tutorial.models.tutorial_model import TutorialModel
from datetime import date
#task_bp = Blueprint('task', __name__)
import os

from .. import bp 

@bp.route('/tutorial')
def tutorial_index():
    result = TutorialModel.get_all()    
    print(result)
    if result['success']:
        return render_template('/tutorial/tutorial/index.html', tutorial = result['data'], hoy=date.today())
    else:
        return render_template('error.html', error = result['error'])
    
@bp.route('/tutorial/create', methods=['GET', 'POST'])
def tutorial_create():    
    if request.method == 'POST':
        try:
            result = TutorialModel.create(request.form)
            flash('tutorial agregado', 'success')
            return redirect(url_for('tutorial.tutorial_index'))
        except Exception as error:
            flash('Error: '+error, 'error')

    return render_template('/tutorial/tutorial/create.html')

@bp.route('/tutorial/update/<int:id>', methods=['GET', 'POST'])
def tutorial_update(id):    
    if request.method == 'POST':
        try:
            result = TutorialModel.update(request.form)
            return redirect(url_for('tutorial.tutorial_index'))
        except Exception as error:
            print(error)
    tutorial = TutorialModel.get_by_id(id)
    if tutorial['success']:
        return render_template('/tutorial/tutorial/update.html', tutorial = tutorial['data'])
    else:
        return render_template('error.html', error = result['error'])

@bp.route('/tutorial/read/<int:id>', methods=['GET', 'POST'])
def tutorial_read(id):    
    tutorial = TutorialModel.get_by_id(id)
    if tutorial['success']:
        return render_template('/tutorial/tutorial/read.html', tutorial = tutorial['data'])
    else:
        return render_template('error.html', error = tutorial['error'])
    

@bp.route('/tutorial/delete/<int:id>', methods=['POST'])
def tutorial_delete(id):
    if request.method == 'POST':
        try:
            result = TutorialModel.delete(id)
            flash('Producto eliminado', 'success')
            return redirect(url_for('tutorial.tutorial_index'))
        except Exception as error:
            flash('Error: ' + error, 'error')
            return redirect(url_for('tutorial.tutorial_index'))
        
@bp.route('/tutorial/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"success": False, "error": "No file part"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"success": False, "error": "No selected file"}), 400

    if file:
        filename = file.filename
        filepath = os.path.join('uploads/tutorial', filename)
        file.save(filepath)

        # Guardar solo la ruta relativa en la base de datos
        relative_path = os.path.join('uploads', filename).replace('\\', '/')

        try:
            TutorialModel.create_file(request.form.get('id', '').strip(), relative_path, filename)

            return jsonify({"success": True, "path": relative_path})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)})

    return jsonify({"success": False, "error": "Upload failed"})

@bp.route('/tutorial/files/<int:tutorial_id>')
def get_files(tutorial_id):
    try:
        files = TutorialModel.get_files_by_tutorial(tutorial_id)
        return jsonify(files)
    except Exception as e:
        return jsonify([]), 500
    
@bp.route('/tutorial/file-delete/<int:file_id>', methods=['POST'])
def delete_file(file_id):
    try:
        # Obtener la ruta antes de borrar (para eliminar el archivo físico)
        file_record = TutorialModel.get_file_by_id(file_id)
        if not file_record:
            return jsonify({"success": False, "error": "Archivo no encontrado"}), 404

        file_path = file_record['ruta']

        # Eliminar registro de la base de datos
        TutorialModel.delete_file_by_id(file_id)

        # Opcional: eliminar el archivo físico del sistema
        if os.path.exists(file_path):
            os.remove(file_path)

        return jsonify({"success": True})
    except Exception as e:
        print("Error al eliminar archivo:", e)
        return jsonify({"success": False, "error": str(e)}), 500