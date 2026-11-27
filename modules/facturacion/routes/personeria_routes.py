# routes/categorias.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime

from modules.facturacion.models.personeria_model import Personeria
from modules.db.personeria_repository import PersoneriaRepository
from modules.db.personeria_direccion_repository import PersoneriaDireccionRepository
from modules.db.ubigeo_repository import UbigeoRepository

from .. import bp 

@bp.route('/personeria')
def personeria_index():
    result = PersoneriaRepository.get_all()
    return render_template('/facturacion/personeria/index.html', list = result)
    # result = Personeria.get_all()    
    # if result['success']:
    #     return render_template('/facturacion/personeria/index.html', list = result['data'])
    # else:
    #     return render_template('error.html', error = result['error'])

@bp.route('/personeria/create', methods=['GET', 'POST'])
def personeria_create():    
    if request.method == 'POST':
        try:
            personeria = PersoneriaRepository.create(request.form)
            if(personeria['success']):
                form_data = request.form.copy()
                form_data['personeria_id'] = personeria['data']
                print(form_data)
                personeria_direccion = PersoneriaDireccionRepository.create(form_data)           

                flash('Producto agregado', 'success')
                return redirect(url_for('facturacion.personeria_index'))
        except Exception as error:
            flash('Error: '+error, 'error')
    return render_template('/facturacion/personeria/create.html')

@bp.route('/personeria/update/<string:uniqueid>', methods=['GET', 'POST'])
def personeria_update(uniqueid):
    if request.method == 'POST':
        try:
            personeria = PersoneriaRepository.get_by_uniqueid(request.form.get('uniqueid'))
            if personeria:
                personeria.razon_social = request.form.get('razon_social', '').strip()
                personeria.nombre_comercial = request.form.get('nombre_comercial', '').strip()
                personeria.tipo_doc = request.form.get('tipo_doc', '').strip()
                personeria.numero_doc = request.form.get('numero_doc', '').strip()
                personeria.contacto = request.form.get('contacto', '').strip()
                personeria.telefono = request.form.get('telefono', '').strip()
                personeria.email = request.form.get('email', '').strip()
                personeria.actualizado_por = 1
                personeria.fecha_actualizacion = datetime.now()

                from modules.db.models import db
                db.session.commit()
                flash('Cliente actualizado correctamente', 'success')
            return redirect(url_for('facturacion.personeria_index'))
        except Exception as error:
            print(error)
            flash(f'Error al actualizar: {str(error)}', 'error')
    personeria = PersoneriaRepository.get_by_uniqueid(uniqueid)
    direcciones = PersoneriaDireccionRepository.get_all_by_personeria(personeria.id)
    return render_template('/facturacion/personeria/update.html', personeria=personeria, direcciones=direcciones)


@bp.route('/personeria/delete/<string:uniqueid>', methods=['POST'])
def personeria_delete(uniqueid):
    if request.method == 'POST':
        try:
            result = Personeria.delete(uniqueid)
            flash('Producto eliminado', 'success')
            return redirect(url_for('facturacion.personeria_index'))
        except Exception as error:
            flash('Error: ' + error, 'error')
            return redirect(url_for('facturacion.personeria_index'))

@bp.route('/personeria/direccion/create', methods=['POST'])
def personeria_direccion_create():
    try:
        personeria_uniqueid = request.form.get('personeria_uniqueid')
        personeria = PersoneriaRepository.get_by_uniqueid(personeria_uniqueid)

        if not personeria:
            flash('Cliente no encontrado', 'error')
            return redirect(url_for('facturacion.personeria_index'))

        form_data = request.form.copy()
        form_data['personeria_id'] = personeria.id

        result = PersoneriaDireccionRepository.create(form_data)

        if result['success']:
            flash('Dirección agregada correctamente', 'success')
        else:
            flash(f'Error al agregar dirección: {result["error"]}', 'error')

        return redirect(url_for('facturacion.personeria_update', uniqueid=personeria_uniqueid))
    except Exception as error:
        print(error)
        flash(f'Error: {str(error)}', 'error')
        return redirect(url_for('facturacion.personeria_index'))

@bp.route('/personeria/direccion/delete/<string:uniqueid>/<string:personeria_uniqueid>', methods=['POST'])
def personeria_direccion_delete(uniqueid, personeria_uniqueid):
    try:
        result = PersoneriaDireccionRepository.delete(uniqueid)

        if result['success']:
            flash('Dirección eliminada correctamente', 'success')
        else:
            flash(f'Error al eliminar dirección: {result["error"]}', 'error')

        return redirect(url_for('facturacion.personeria_update', uniqueid=personeria_uniqueid))
    except Exception as error:
        print(error)
        flash(f'Error: {str(error)}', 'error')
        return redirect(url_for('facturacion.personeria_update', uniqueid=personeria_uniqueid))

@bp.route('/personeria/ubigeo/search/<string:q>')
def personeria_ubigeo_search(q):
    try:
        ubigeos = UbigeoRepository.search(q)
        result = [ubigeo.to_dict() for ubigeo in ubigeos]
        return jsonify(result)
    except Exception as error:
        print(error)
        return jsonify({'error': str(error)}), 500