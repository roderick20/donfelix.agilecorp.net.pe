from flask import session
from util.database import db
from datetime import datetime

class UsuarioRolModel:

    @staticmethod
    def get_roles_by_usuario(usuario_id):
        """Obtiene todos los roles asignados a un usuario"""
        try:
            query = """
                SELECT ur.*, r.nombre as rol_nombre, r.descripcion as rol_descripcion
                FROM usuario_roles ur
                INNER JOIN roles r ON ur.rol_id = r.id
                WHERE ur.usuario_id = %s
            """
            data = db.query(query, (usuario_id,))
            return {"success": True, "data": data}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_usuarios_by_rol(rol_id):
        """Obtiene todos los usuarios que tienen un rol específico"""
        try:
            query = """
                SELECT ur.*, u.nombre, u.username, u.email
                FROM usuario_roles ur
                INNER JOIN usuario u ON ur.usuario_id = u.id
                WHERE ur.rol_id = %s
            """
            data = db.query(query, (rol_id,))
            return {"success": True, "data": data}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def assign_rol(usuario_id, rol_id):
        """Asigna un rol a un usuario"""
        try:
            asignado_por = session.get('user_id')

            query = """
                INSERT INTO usuario_roles
                    (usuario_id, rol_id, asignado_por)
                VALUES
                    (%s, %s, %s)
            """
            data = db.execute(query, (usuario_id, rol_id, asignado_por))
            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            # Si es error de duplicado (por el UNIQUE constraint)
            if "Duplicate entry" in str(error) or "unique_usuario_rol" in str(error):
                return {"success": False, "error": "El usuario ya tiene ese rol asignado"}
            return {"success": False, "error": str(error)}

    @staticmethod
    def remove_rol(usuario_id, rol_id):
        """Remueve un rol de un usuario"""
        try:
            query = "DELETE FROM usuario_roles WHERE usuario_id = %s AND rol_id = %s"
            data = db.execute(query, (usuario_id, rol_id))
            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def remove_all_roles_from_usuario(usuario_id):
        """Remueve todos los roles de un usuario"""
        try:
            query = "DELETE FROM usuario_roles WHERE usuario_id = %s"
            data = db.execute(query, (usuario_id,))
            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def sync_roles(usuario_id, rol_ids):
        """
        Sincroniza los roles de un usuario.
        Elimina los roles que no están en la lista y agrega los nuevos.
        """
        try:
            # Primero, obtenemos los roles actuales
            current_roles_result = UsuarioRolModel.get_roles_by_usuario(usuario_id)
            if not current_roles_result['success']:
                return current_roles_result

            current_role_ids = [r['rol_id'] for r in current_roles_result['data']]

            # Convertir rol_ids a enteros
            new_role_ids = [int(rid) for rid in rol_ids] if rol_ids else []

            # Roles a eliminar (están en current pero no en new)
            roles_to_remove = set(current_role_ids) - set(new_role_ids)

            # Roles a agregar (están en new pero no en current)
            roles_to_add = set(new_role_ids) - set(current_role_ids)

            # Eliminar roles
            for rol_id in roles_to_remove:
                result = UsuarioRolModel.remove_rol(usuario_id, rol_id)
                if not result['success']:
                    return result

            # Agregar roles
            for rol_id in roles_to_add:
                result = UsuarioRolModel.assign_rol(usuario_id, rol_id)
                if not result['success']:
                    return result

            return {"success": True, "data": "Roles sincronizados correctamente"}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def has_rol(usuario_id, rol_id):
        """Verifica si un usuario tiene un rol específico"""
        try:
            query = "SELECT id FROM usuario_roles WHERE usuario_id = %s AND rol_id = %s"
            data = db.query(query, (usuario_id, rol_id))
            return {"success": True, "data": len(data) > 0}
        except Exception as error:
            return {"success": False, "error": str(error)}
