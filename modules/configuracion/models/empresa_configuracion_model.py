from util.database import db
from datetime import datetime

class EmpresaConfiguracionModel:

    @staticmethod
    def get_all():
        """Obtiene todas las configuraciones ordenadas por grupo y orden"""
        try:
            query = "SELECT * FROM empresa_configuracion ORDER BY grupo, orden, clave"
            configs = db.query(query)

            if configs is None:
                return {"success": False, "error": "Error al consultar la base de datos. Verifica que la tabla existe."}

            configs_list = []
            for config in configs:
                config_dict = config._asdict() if hasattr(config, '_asdict') else dict(config)
                configs_list.append(config_dict)

            return {"success": True, "data": configs_list}
        except Exception as error:
            print(f"Error en get_all: {error}")
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_by_grupo(grupo):
        """Obtiene configuraciones de un grupo específico"""
        try:
            query = "SELECT * FROM empresa_configuracion WHERE grupo = %s ORDER BY orden, clave"
            configs = db.query(query, (grupo,))

            if configs is None:
                return {"success": False, "error": "Error al consultar la base de datos"}

            configs_list = []
            for config in configs:
                config_dict = config._asdict() if hasattr(config, '_asdict') else dict(config)
                configs_list.append(config_dict)

            return {"success": True, "data": configs_list}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_by_clave(clave):
        """Obtiene una configuración por su clave"""
        try:
            query = "SELECT * FROM empresa_configuracion WHERE clave = %s"
            data = db.query(query, (clave,))
            if data:
                config = data[0]
                config_dict = config._asdict() if hasattr(config, '_asdict') else dict(config)
                return {"success": True, "data": config_dict}
            return {"success": False, "error": "Configuración no encontrada"}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_by_id(id):
        """Obtiene una configuración por su ID"""
        try:
            query = "SELECT * FROM empresa_configuracion WHERE id = %s"
            data = db.query(query, (id,))
            if data:
                config = data[0]
                config_dict = config._asdict() if hasattr(config, '_asdict') else dict(config)
                return {"success": True, "data": config_dict}
            return {"success": False, "error": "Configuración no encontrada"}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_valor(clave, default=None):
        """Obtiene solo el valor de una configuración"""
        try:
            result = EmpresaConfiguracionModel.get_by_clave(clave)
            if result['success']:
                return result['data'].get('valor', default)
            return default
        except Exception:
            return default

    @staticmethod
    def create(form_data):
        """Crea una nueva configuración"""
        try:
            clave = form_data.get('clave', '').strip()
            valor = form_data.get('valor', '').strip()
            tipo = form_data.get('tipo', 'texto')
            descripcion = form_data.get('descripcion', '').strip()
            grupo = form_data.get('grupo', 'general').strip()
            orden = form_data.get('orden', 0)
            requerido = 1 if form_data.get('requerido') == '1' else 0

            # Validaciones
            if not clave:
                return {"success": False, "error": "La clave es requerida"}

            query = """
                INSERT INTO empresa_configuracion
                    (clave, valor, tipo, descripcion, grupo, orden, requerido)
                VALUES
                    (%s, %s, %s, %s, %s, %s, %s)
            """
            data = db.execute(query, (clave, valor, tipo, descripcion, grupo, orden, requerido))
            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def update(form_data):
        """Actualiza una configuración existente"""
        try:
            id = form_data.get('id', '').strip()
            clave = form_data.get('clave', '').strip()
            valor = form_data.get('valor', '').strip()
            tipo = form_data.get('tipo', 'texto')
            descripcion = form_data.get('descripcion', '').strip()
            grupo = form_data.get('grupo', 'general').strip()
            orden = form_data.get('orden', 0)
            requerido = 1 if form_data.get('requerido') == '1' else 0

            # Validaciones
            if not clave:
                return {"success": False, "error": "La clave es requerida"}

            query = """
                UPDATE empresa_configuracion SET
                    clave = %s,
                    valor = %s,
                    tipo = %s,
                    descripcion = %s,
                    grupo = %s,
                    orden = %s,
                    requerido = %s
                WHERE id = %s
            """
            data = db.execute(query, (clave, valor, tipo, descripcion, grupo, orden, requerido, id))
            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def update_valor(clave, valor):
        """Actualiza solo el valor de una configuración por su clave"""
        try:
            query = "UPDATE empresa_configuracion SET valor = %s WHERE clave = %s"
            data = db.execute(query, (valor, clave))
            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def delete(id):
        """Elimina una configuración"""
        try:
            query = "DELETE FROM empresa_configuracion WHERE id = %s"
            data = db.execute(query, (id,))
            return {"success": True, "data": data}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_grupos():
        """Obtiene la lista de grupos disponibles"""
        try:
            query = "SELECT DISTINCT grupo FROM empresa_configuracion ORDER BY grupo"
            grupos = db.query(query)

            if grupos is None:
                return {"success": False, "error": "Error al consultar la base de datos"}

            grupos_list = []
            for grupo in grupos:
                grupo_dict = grupo._asdict() if hasattr(grupo, '_asdict') else dict(grupo)
                grupos_list.append(grupo_dict['grupo'])

            return {"success": True, "data": grupos_list}
        except Exception as error:
            return {"success": False, "error": str(error)}
