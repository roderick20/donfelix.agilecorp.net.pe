from flask import session
from util.database import db
import uuid
from datetime import datetime
import bcrypt
from flask  import current_app

class RecursoUrlModel:

    @staticmethod
    def load_routes_to_db():
        with current_app.app_context():
            current_endpoints = {
                rule.endpoint
                for rule in current_app.url_map.iter_rules()
                if rule.endpoint != 'static'
            }

            for rule in current_app.url_map.iter_rules():
                if rule.endpoint == 'static':
                    continue

                view_func = current_app.view_functions.get(rule.endpoint)
                # nombre explícito o NULL
                nombre_menu = getattr(view_func, '_menu_nombre', '')

                module, _, _ = rule.endpoint.partition('.')
                methods = ','.join(sorted(rule.methods - {'HEAD', 'OPTIONS'}))

                db.execute("""
                    INSERT INTO recurso_url
                        (endpoint, url_pattern, methods, module, menu_nombre)
                    VALUES (%s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        url_pattern  = VALUES(url_pattern),
                        methods      = VALUES(methods),
                        module       = VALUES(module),
                        menu_nombre  = VALUES(menu_nombre)
                """, (rule.endpoint, rule.rule, methods, module, nombre_menu))

            # ---- limpieza: borrar endpoints que ya no existen ----
            if current_endpoints:
                placeholders = ','.join(['%s'] * len(current_endpoints))
                db.execute(f"""
                    DELETE FROM recurso_url
                    WHERE endpoint NOT IN ({placeholders})
                """, tuple(current_endpoints))
            else:
                db.execute("DELETE FROM recurso_url")

    # @staticmethod
    # def load_routes_to_db():
    #     with current_app.app_context():
    #         current_endpoints = {
    #             rule.endpoint
    #             for rule in current_app.url_map.iter_rules()
    #             if rule.endpoint != 'static'
    #         }

    #         for rule in current_app.url_map.iter_rules():
    #             if rule.endpoint == 'static':
    #                 continue

    #             # Obtener la función original
    #             view_func = current_app.view_functions.get(rule.endpoint)
    #             # if not view_func:
    #             #     continue

    #             # Leer el nombre del menú si existe
    #             nombre_menu = getattr(view_func, '_menu_nombre', '')
    #             # if not nombre_menu:
    #             #     continue  # solo registramos rutas que tengan @menu_nombre

    #             module, _, _ = rule.endpoint.partition('.')  # ← extrae módulo
    #             methods = ','.join(sorted(rule.methods - {'HEAD', 'OPTIONS'}))

    #             db.execute("""
    #                 INSERT INTO recurso_url (endpoint, url_pattern, methods, module, menu_nombre)
    #                 VALUES (%s, %s, %s, %s, %s)
    #                 ON DUPLICATE KEY UPDATE
    #                     url_pattern = VALUES(url_pattern),
    #                     methods = VALUES(methods),
    #                     module = VALUES(module),
    #                     menu_nombre = VALUES(menu_nombre)   
    #             """, (rule.endpoint, rule.rule, methods, module,nombre_menu))

    #         if current_endpoints:
    #             placeholders = ','.join(['%s'] * len(current_endpoints))
    #             db.execute(f"""
    #                 DELETE FROM recurso_url
    #                 WHERE endpoint NOT IN ({placeholders})
    #             """, tuple(current_endpoints))
    #         else:
    #             db.execute("DELETE FROM recurso_url")

    # @staticmethod
    # def load_routes_to_db():
    #     with current_app.app_context():
          

    #         # 1. Obtener todos los endpoints actuales de la app
    #         current_endpoints = {
    #             rule.endpoint
    #             for rule in current_app.url_map.iter_rules()
    #             if rule.endpoint != 'static'
    #         }

    #         # 2. Insertar o actualizar rutas actuales
    #         for rule in current_app.url_map.iter_rules():
    #             print(rule)
    #             if rule.endpoint == 'static':
    #                 continue

    #             methods = ','.join(sorted(rule.methods - {'HEAD', 'OPTIONS'}))

    #             db.execute("""
    #                 INSERT INTO system_routes (endpoint, url_pattern, methods)
    #                 VALUES (%s, %s, %s)
    #                 ON DUPLICATE KEY UPDATE
    #                     url_pattern = VALUES(url_pattern),
    #                     methods = VALUES(methods)
    #             """, (rule.endpoint, rule.rule, methods))

    #         # 3. Eliminar rutas que ya no existen
    #         if current_endpoints:
    #             format_strings = ','.join(['%s'] * len(current_endpoints))
    #             db.execute(f"""
    #                 DELETE FROM system_routes
    #                 WHERE endpoint NOT IN ({format_strings})
    #             """, tuple(current_endpoints))
    #         else:
    #             # Si no hay endpoints (raro), vaciar tabla
    #             db.execute("DELETE FROM system_routes")

           