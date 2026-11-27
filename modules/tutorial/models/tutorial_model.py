import psycopg2
from psycopg2.extras import RealDictCursor
import re
from html import escape

# Configuración de la base de datos (ajusta según tu entorno)
DB_CONFIG = {
    'host': '155.117.43.66',
    'database': 'agilex',
    'user': 'postgres',
    'password': 'Aladino#09',
    'port': 5432
}

class TutorialModel:

    @staticmethod
    def get_connection():
        return psycopg2.connect(**DB_CONFIG)

    # --- CRUD ---

    @staticmethod
    def get_all():
        try:
            with TutorialModel.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute("SELECT * FROM tutorial;")
                    rows = cur.fetchall() 
                    return { "success": True, "data": rows }
        except Exception as error:
            return { "success": False, "error": str(error) }  

    @staticmethod
    def create(form_data) -> int:
        try:
            values = {
                'titulo': form_data.get('titulo', '').strip(),
                'contenido':  form_data.get('contenido', '').strip()
            }
            with TutorialModel.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO tutorial (titulo, contenido)
                        VALUES (%(titulo)s, %(contenido)s)
                        RETURNING id;
                    """, (values))
                    return cur.fetchone()[0]
        except Exception as error:
            return { "success": False, "error": str(error) }  

    @staticmethod
    def get_by_id(id: int):
        try:
            with TutorialModel.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute("SELECT * FROM tutorial WHERE id = %s;", (id,))
                    row = cur.fetchone() 
                    return { "success": True, "data": row }
        except Exception as error:
            return { "success": False, "error": str(error) }  

    @staticmethod
    def update(form_data):
        try:
            values = {
                    'id': form_data.get('id', '').strip(),
                    'titulo': form_data.get('titulo', '').strip(),
                    'contenido':  form_data.get('contenido', '').strip()
            }
            print(values)
            with TutorialModel.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        UPDATE tutorial
                        SET titulo = %(titulo)s, contenido = %(contenido)s
                        WHERE id = %(id)s;
                    """, (values))
        except Exception as error:
            return { "success": False, "error": str(error) } 

    @staticmethod
    def delete(id: int):
        with TutorialModel.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM tutorial WHERE id = %s;", (id,))

    @staticmethod
    def create_file(tutorial_id: int, ruta: str, nombre: str):
        try:
            values = {
                'tutorial_id': tutorial_id,
                'nombre':  nombre,
                'ruta': ruta
            }
            
            with TutorialModel.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO tutorial_file (tutorial_id, nombre, ruta)
                        VALUES (%(tutorial_id)s, %(nombre)s, %(ruta)s)
                        RETURNING id;
                    """, (values))
                    return cur.fetchone()[0]
        except Exception as error:
            print(str(error))
            return { "success": False, "error": str(error) }  
        
    @staticmethod
    def get_files_by_tutorial(tutorial_id: int):
        with TutorialModel.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT id, nombre, ruta
                    FROM tutorial_file
                    WHERE tutorial_id = %s
                    ORDER BY id DESC
                """, (tutorial_id,))
                columns = [desc[0] for desc in cur.description]
                return [dict(zip(columns, row)) for row in cur.fetchall()]

    @staticmethod
    def get_file_by_id(file_id: int):
        with TutorialModel.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id, nombre, ruta FROM tutorial_file WHERE id = %s", (file_id,))
                row = cur.fetchone()
                if row:
                    columns = [desc[0] for desc in cur.description]
                    return dict(zip(columns, row))
                return None

    @staticmethod
    def delete_file_by_id(file_id: int):
        with TutorialModel.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM tutorial_file WHERE id = %s", (file_id,))
                conn.commit()