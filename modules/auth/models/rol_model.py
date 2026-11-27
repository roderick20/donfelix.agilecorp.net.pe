from flask import session
from util.database import db
from datetime import datetime

class RolModel:

    @staticmethod
    def get_all():
        try:
            query = "SELECT * FROM roles ORDER BY nombre"
            data = db.query(query)
            return {"success": True, "data": data}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_by_id(id):
        try:
            query = "SELECT * FROM roles WHERE id = %s"
            data = db.query(query, (id,))
            if data:
                return {"success": True, "data": data[0]}
            return {"success": False, "error": "Rol no encontrado"}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_activos():
        try:
            query = "SELECT * FROM roles WHERE activo = 1 ORDER BY nombre"
            data = db.query(query)
            return {"success": True, "data": data}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def create(form_data):
        try:
            nombre = form_data.get('nombre', '').strip()
            descripcion = form_data.get('descripcion', '').strip()
            activo = form_data.get('activo', 0)
            es_super_admin = form_data.get('es_super_admin', 0)

            # Validar que el nombre no esté vacío
            if not nombre:
                return {"success": False, "error": "El nombre del rol es requerido"}

            query = """
                INSERT INTO roles
                    (nombre, descripcion, activo, es_super_admin)
                VALUES
                    (%s, %s, %s, %s)
            """
            data = db.execute(query, (nombre, descripcion, activo, es_super_admin))
            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def update(form_data):
        try:
            id = form_data.get('id', '').strip()
            nombre = form_data.get('nombre', '').strip()
            descripcion = form_data.get('descripcion', '').strip()
            activo = form_data.get('activo', 0)
            es_super_admin = form_data.get('es_super_admin', 0)

            # Validar que el nombre no esté vacío
            if not nombre:
                return {"success": False, "error": "El nombre del rol es requerido"}

            query = """
                UPDATE roles SET
                    nombre = %s,
                    descripcion = %s,
                    activo = %s,
                    es_super_admin = %s
                WHERE id = %s
            """
            data = db.execute(query, (nombre, descripcion, activo, es_super_admin, id))
            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def delete(id):
        try:
            # Verificar que no sea un rol super admin antes de eliminar
            rol = RolModel.get_by_id(id)
            if rol['success'] and rol['data'].get('es_super_admin') == 1:
                return {"success": False, "error": "No se puede eliminar el rol de Super Administrador"}

            query = "DELETE FROM roles WHERE id = %s"
            data = db.execute(query, (id,))
            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}
