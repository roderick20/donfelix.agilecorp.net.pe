# database.py
import mysql.connector
from mysql.connector import Error
from util.config import Config
from collections import namedtuple
from datetime import datetime, date
from decimal import Decimal
from typing import Any, List, Union
from sqlalchemy import inspect
from sqlalchemy.orm import collections
from typing import Any, Dict, List, Set, Union
from datetime import datetime, date
from decimal import Decimal

class Database:
    def __init__(self):
        self.config = {
            'host': Config.MYSQL_HOST,
            'user': Config.MYSQL_USER,
            'password': Config.MYSQL_PASSWORD,
            'database': Config.MYSQL_DATABASE,
            'port': getattr(Config, 'MYSQL_PORT', 3306),
            'charset': 'utf8mb4',  # Soporte completo de UTF-8 en MySQL
            'autocommit': False,
            'use_unicode': True
        }

    def get_connection(self):
        try:
            conn = mysql.connector.connect(**self.config)
            return conn
        except Error as e:
            print(f"Error conectando a MySQL: {e}")
            return None

    def execute(self, query, params=None):
        """Ejecuta una consulta de escritura (INSERT, UPDATE, DELETE). Devuelve lastrowid si aplica."""
        connection = self.get_connection()
        if not connection:
            return None

        try:
            cursor = connection.cursor()
            cursor.execute(query, params or ())
            connection.commit()

            # En MySQL, lastrowid está disponible directamente
            return cursor.lastrowid
        except Error as e:
            print(f"Error ejecutando query: {e}")
            connection.rollback()
            return None
        finally:
            cursor.close()
            connection.close()

    def query(self, query, params=None):
        """Ejecuta una consulta de lectura y devuelve una lista de namedtuples."""
        connection = self.get_connection()
        if not connection:
            return None

        try:
            cursor = connection.cursor()
            cursor.execute(query, params or ())
            rows = cursor.fetchall()

            if not rows:
                return []

            # Obtener nombres de columnas
            columns = [col[0] for col in cursor.description]
            # Normalizar nombres para ser válidos en namedtuple
            columns = [col.replace(' ', '_').replace('-', '_').replace('.', '_') for col in columns]

            Row = namedtuple('Row', columns, rename=True)
            return [Row(*row) for row in rows]

        except Error as e:
            print(f"Error ejecutando query: {e}")
            return None
        finally:
            cursor.close()
            connection.close()

    def execute_query(self, query, params=None, fetch=False):
        """Método genérico: si fetch=True, devuelve resultados; si no, ejecuta y confirma."""
        connection = self.get_connection()
        if not connection:
            return None

        try:
            cursor = connection.cursor()
            cursor.execute(query, params or ())

            if fetch:
                return cursor.fetchall()
            else:
                connection.commit()
                return True
        except Error as e:
            print(f"Error ejecutando query: {e}")
            connection.rollback()
            return None
        finally:
            cursor.close()
            connection.close()


# Instancia global
db = Database()

def row_to_dict(row):
    """Convierte un Row (de SQLAlchemy, MySQL, etc.) a dict si tiene _mapping; 
       si no, usa __dict__ o asume namedtuple."""
    if hasattr(row, '_mapping'):
        return dict(row._mapping)
    elif hasattr(row, '_asdict'):
        return row._asdict()
    elif hasattr(row, '__dict__'):
        return row.__dict__
    else:
        # Último recurso: asumir que es una tupla con campos conocidos (NO recomendado)
        raise TypeError("No se puede serializar el objeto Row")

def sqlalchemy_obj_to_dict(
    obj: Any,
    visited: Set = None,
    max_depth: int = 5,
    current_depth: int = 0
) -> Union[Dict, List, str, int, float, bool, None]:
    if visited is None:
        visited = set()

    if obj is None:
        return None

    if isinstance(obj, (str, int, float, bool)):
        return obj

    if isinstance(obj, (datetime, date)):
        return obj.isoformat()

    if isinstance(obj, Decimal):
        return float(obj)

    if isinstance(obj, bytes):
        try:
            return obj.decode('utf-8')
        except UnicodeDecodeError:
            return obj.hex()

    if isinstance(obj, (list, tuple, collections.InstrumentedList)):
        return [
            sqlalchemy_obj_to_dict(item, visited, max_depth, current_depth)
            for item in obj
        ]

    if isinstance(obj, dict):
        return {
            k: sqlalchemy_obj_to_dict(v, visited, max_depth, current_depth)
            for k, v in obj.items()
        }

    # Caso: objeto SQLAlchemy
    if hasattr(obj, '__table__'):
        obj_id = id(obj)
        if obj_id in visited:
            return f"<Cyclic reference to {obj.__class__.__name__}>"

        if current_depth >= max_depth:
            return {c.name: getattr(obj, c.name, None) for c in obj.__table__.columns}

        visited.add(obj_id)
        result = {}

        # 1. Serializar columnas
        for column in obj.__table__.columns:
            value = getattr(obj, column.name, None)
            result[column.name] = sqlalchemy_obj_to_dict(
                value, visited, max_depth, current_depth + 1
            )

        # 2. Serializar relaciones (clave adicional)
        try:
            insp = inspect(obj.__class__)
            for rel_name, rel in insp.relationships.items():
                try:
                    rel_value = getattr(obj, rel_name, None)
                    result[rel_name] = sqlalchemy_obj_to_dict(
                        rel_value, visited, max_depth, current_depth + 1
                    )
                except Exception:
                    # Evita errores por lazy loading no inicializado
                    result[rel_name] = f"<Unloaded relationship '{rel_name}'>"
        except Exception:
            pass  # Si no se puede inspeccionar, omitir relaciones

        visited.discard(obj_id)
        return result

    return str(obj)

