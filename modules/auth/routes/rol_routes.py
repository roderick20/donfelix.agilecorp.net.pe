from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify

from modules.auth.models.rol_model import RolModel

from .. import bp

@bp.route('/rol')
def rol_index():
    result = RolModel.get_all()
    if result['success']:
        return render_template('/auth/rol/index.html', list=result['data'])
    else:
        return render_template('error.html', error=result['error'])

@bp.route('/rol/create', methods=['GET', 'POST'])
def rol_create():
    if request.method == 'POST':
        try:
            result = RolModel.create(request.form)
            if result['success']:
                flash('Rol agregado correctamente', 'success')
                return redirect(url_for('auth.rol_index'))
            else:
                flash(result['error'], 'error')
                return render_template('/auth/rol/create.html')
        except Exception as error:
            flash(f'Error: {str(error)}', 'error')
            return render_template('/auth/rol/create.html')
    return render_template('/auth/rol/create.html')

@bp.route('/rol/update/<int:id>', methods=['GET', 'POST'])
def rol_update(id):
    if request.method == 'POST':
        try:
            result = RolModel.update(request.form)
            if result['success']:
                flash('Rol actualizado correctamente', 'success')
                return redirect(url_for('auth.rol_index'))
            else:
                flash(result['error'], 'error')
        except Exception as error:
            flash(f'Error: {str(error)}', 'error')

    rol = RolModel.get_by_id(id)
    if rol['success']:
        return render_template('/auth/rol/update.html', rol=rol['data'])
    else:
        flash(rol['error'], 'error')
        return redirect(url_for('auth.rol_index'))

@bp.route('/rol/delete/<int:id>', methods=['POST'])
def rol_delete(id):
    if request.method == 'POST':
        try:
            result = RolModel.delete(id)
            if result['success']:
                flash('Rol eliminado correctamente', 'success')
            else:
                flash(result['error'], 'error')
        except Exception as error:
            flash(f'Error: {str(error)}', 'error')
        return redirect(url_for('auth.rol_index'))
