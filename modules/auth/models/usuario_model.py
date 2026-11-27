from flask import session
from util.database import db
from datetime import datetime
import bcrypt

class UsuarioModel:

    @staticmethod
    def get_all():
        try:
            query = "SELECT * FROM usuario ORDER BY nombre"
            usuarios = db.query(query)

            # Convertir namedtuples a diccionarios
            usuarios_list = []
            for usuario in usuarios:
                usuario_dict = usuario._asdict() if hasattr(usuario, '_asdict') else dict(usuario)

                # Obtener roles del usuario
                roles_query = """
                    SELECT r.id, r.nombre, r.descripcion, r.es_super_admin
                    FROM roles r
                    INNER JOIN usuario_roles ur ON ur.rol_id = r.id
                    WHERE ur.usuario_id = %s
                    ORDER BY r.nombre
                """
                roles = db.query(roles_query, (usuario_dict['id'],))

                # Convertir roles a diccionarios también
                roles_list = [rol._asdict() if hasattr(rol, '_asdict') else dict(rol) for rol in roles]
                usuario_dict['roles'] = roles_list

                usuarios_list.append(usuario_dict)

            return {"success": True, "data": usuarios_list}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_by_id(id):
        try:
            query = "SELECT * FROM usuario WHERE id = %s"
            data = db.query(query, (id,))
            if data:
                usuario = data[0]
                usuario_dict = usuario._asdict() if hasattr(usuario, '_asdict') else dict(usuario)
                return {"success": True, "data": usuario_dict}
            return {"success": False, "error": "Usuario no encontrado"}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_with_roles(id):
        """Obtiene un usuario con sus roles asignados"""
        try:
            # Obtener usuario
            usuario_result = UsuarioModel.get_by_id(id)
            if not usuario_result['success']:
                return usuario_result

            usuario = usuario_result['data']

            # Obtener roles del usuario
            query = """
                SELECT r.*
                FROM roles r
                INNER JOIN usuario_roles ur ON ur.rol_id = r.id
                WHERE ur.usuario_id = %s
            """
            roles = db.query(query, (id,))

            # Convertir roles a diccionarios
            roles_list = [rol._asdict() if hasattr(rol, '_asdict') else dict(rol) for rol in roles]
            usuario['roles'] = roles_list

            return {"success": True, "data": usuario}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def create(form_data):
        try:
            username = form_data.get('username', '').strip()
            email = form_data.get('email', '').strip()
            password = form_data.get('password', '').strip()
            nombre = form_data.get('nombre', '').strip()
            habilitado = 1 if form_data.get('habilitado') == '1' else 0

            # Validaciones
            if not username or not email or not password or not nombre:
                return {"success": False, "error": "Todos los campos son requeridos"}

            # Hash password
            password_bytes = password.encode('utf-8')
            salt = bcrypt.gensalt()
            password_hash = bcrypt.hashpw(password_bytes, salt)

            creado_por = session.get('user_id')

            query = """
                INSERT INTO usuario
                    (username, email, password, nombre, habilitado, creado_por)
                VALUES
                    (%s, %s, %s, %s, %s, %s)
            """
            data = db.execute(query, (username, email, password_hash.decode('utf-8'), nombre, habilitado, creado_por))
            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def update(form_data):
        try:
            id = form_data.get('id', '').strip()
            username = form_data.get('username', '').strip()
            email = form_data.get('email', '').strip()
            nombre = form_data.get('nombre', '').strip()
            habilitado = 1 if form_data.get('habilitado') == '1' else 0
            password = form_data.get('password', '').strip()

            # Validaciones
            if not username or not email or not nombre:
                return {"success": False, "error": "Los campos username, email y nombre son requeridos"}

            modificado_por = session.get('user_id')

            # Si se proporciona una nueva contraseña, actualizarla
            if password:
                password_bytes = password.encode('utf-8')
                salt = bcrypt.gensalt()
                password_hash = bcrypt.hashpw(password_bytes, salt)

                query = """
                    UPDATE usuario SET
                        username = %s,
                        email = %s,
                        password = %s,
                        nombre = %s,
                        habilitado = %s,
                        modificado_por = %s
                    WHERE id = %s
                """
                data = db.execute(query, (username, email, password_hash.decode('utf-8'), nombre, habilitado, modificado_por, id))
            else:
                # No actualizar contraseña
                query = """
                    UPDATE usuario SET
                        username = %s,
                        email = %s,
                        nombre = %s,
                        habilitado = %s,
                        modificado_por = %s
                    WHERE id = %s
                """
                data = db.execute(query, (username, email, nombre, habilitado, modificado_por, id))

            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def delete(id):
        try:
            query = "DELETE FROM usuario WHERE id = %s"
            data = db.execute(query, (id,))
            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}
