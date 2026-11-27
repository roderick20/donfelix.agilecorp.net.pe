from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify

from modules.auth.models.usuario_model import UsuarioModel
from modules.auth.models.recurso_url_model import RecursoUrlModel
from modules.auth.models.rol_model import RolModel
from modules.auth.models.usuario_rol_model import UsuarioRolModel

from .. import bp

@bp.route('/usuario')
def usuario_index():
    result = UsuarioModel.get_all()
    if result['success']:
        return render_template('/auth/usuario/index.html', list=result['data'])
    else:
        return render_template('error.html', error=result['error'])

@bp.route('/usuario/rutas')
def usuario_rutas():
    RecursoUrlModel.load_routes_to_db()
    return redirect(url_for('auth.usuario_index'))

@bp.route('/usuario/create', methods=['GET', 'POST'])
def usuario_create():
    if request.method == 'POST':
        try:
            result = UsuarioModel.create(request.form)
            if result['success']:
                # Obtener el ID del usuario recién creado
                usuario_id = result['data']

                # Asignar roles si fueron seleccionados
                selected_roles = request.form.getlist('roles[]')
                if selected_roles:
                    sync_result = UsuarioRolModel.sync_roles(usuario_id, selected_roles)
                    if not sync_result['success']:
                        flash(f"Usuario creado pero error al asignar roles: {sync_result['error']}", 'warning')
                        return redirect(url_for('auth.usuario_index'))

                flash('Usuario agregado correctamente', 'success')
                return redirect(url_for('auth.usuario_index'))
            else:
                flash(result['error'], 'error')
                roles_result = RolModel.get_all()
                return render_template('/auth/usuario/create.html', roles=roles_result['data'] if roles_result['success'] else [])
        except Exception as error:
            flash(f'Error: {str(error)}', 'error')
            roles_result = RolModel.get_all()
            return render_template('/auth/usuario/create.html', roles=roles_result['data'] if roles_result['success'] else [])

    # GET request - mostrar formulario
    roles_result = RolModel.get_all()
    return render_template('/auth/usuario/create.html', roles=roles_result['data'] if roles_result['success'] else [])

@bp.route('/usuario/update/<int:id>', methods=['GET', 'POST'])
def usuario_update(id):
    if request.method == 'POST':
        try:
            result = UsuarioModel.update(request.form)
            if result['success']:
                # Sincronizar roles
                selected_roles = request.form.getlist('roles[]')
                sync_result = UsuarioRolModel.sync_roles(id, selected_roles)

                if not sync_result['success']:
                    flash(f"Usuario actualizado pero error al sincronizar roles: {sync_result['error']}", 'warning')
                    return redirect(url_for('auth.usuario_index'))

                flash('Usuario actualizado correctamente', 'success')
                return redirect(url_for('auth.usuario_index'))
            else:
                flash(result['error'], 'error')
        except Exception as error:
            flash(f'Error: {str(error)}', 'error')

    # Obtener usuario con sus roles
    try:
        usuario = UsuarioModel.get_with_roles(id)
        roles_result = RolModel.get_all()

        if usuario['success']:
            return render_template('/auth/usuario/update.html',
                                 usuario=usuario['data'],
                                 roles=roles_result['data'] if roles_result['success'] else [])
        else:
            flash(usuario['error'], 'error')
            return redirect(url_for('auth.usuario_index'))
    except Exception as error:
        flash(f'Error al cargar usuario: {str(error)}', 'error')
        return redirect(url_for('auth.usuario_index'))

@bp.route('/usuario/delete/<int:id>', methods=['POST'])
def usuario_delete(id):
    if request.method == 'POST':
        try:
            result = UsuarioModel.delete(id)
            if result['success']:
                flash('Usuario eliminado correctamente', 'success')
            else:
                flash(result['error'], 'error')
        except Exception as error:
            flash(f'Error: {str(error)}', 'error')
        return redirect(url_for('auth.usuario_index'))