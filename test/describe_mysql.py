import mysql.connector
from mysql.connector import Error
# Conexión a la base de datos



import mysql.connector
from mysql.connector import Error

def generar_create_table( table_name):
    try:
        conexion = mysql.connector.connect(
            host='155.117.43.66',
            database='ecomisti',
            user='uecomisti',
            password='Aladino?09'
        )

        database='ecomisti'

        cursor = conexion.cursor(dictionary=True)

        # Validar nombre de tabla (básico)
        if not table_name.replace('_', '').replace('-', '').isalnum():
            raise ValueError("Nombre de tabla no válido")

        # 1. Obtener columnas
        query_cols = """
        SELECT 
            COLUMN_NAME,
            COLUMN_TYPE,
            IS_NULLABLE,
            COLUMN_DEFAULT,
            EXTRA,
            COLUMN_KEY
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
        ORDER BY ORDINAL_POSITION
        """
        cursor.execute(query_cols, (database, table_name))
        columnas = cursor.fetchall()

        if not columnas:
            print(f"La tabla '{table_name}' no existe en la base de datos '{database}'.")
            return

        # 2. Construir definición de columnas
        column_defs = []
        primary_keys = []
        unique_keys = []

        for col in columnas:
            nombre = col['COLUMN_NAME']
            tipo = col['COLUMN_TYPE']
            nulo = "NULL" if col['IS_NULLABLE'] == 'YES' else "NOT NULL"
            extra = col['EXTRA']
            col_key = col['COLUMN_KEY']
            default = col['COLUMN_DEFAULT']

            # Manejar valor por defecto
            if default is None:
                if col['IS_NULLABLE'] == 'YES':
                    default_str = ""
                else:
                    default_str = ""
            else:
                # Escapar valores string
                if isinstance(default, str) and default.upper() not in ('CURRENT_TIMESTAMP', 'NULL'):
                    default_str = f" DEFAULT '{default}'"
                else:
                    default_str = f" DEFAULT {default}"

            # Construir definición
            col_def = f"`{nombre}` {tipo} {nulo}{default_str}"
            if extra:
                col_def += f" {extra.upper()}"

            column_defs.append(col_def)

            # Registrar claves
            if col_key == 'PRI':
                primary_keys.append(nombre)
            elif col_key == 'UNI':
                unique_keys.append(nombre)

        # 3. Armar sentencia CREATE TABLE
        create_sql = f"CREATE TABLE `{table_name}` (\n    "
        create_sql += ",\n    ".join(column_defs)

        if primary_keys:
            pk_list = ", ".join([f"`{k}`" for k in primary_keys])
            create_sql += f",\n    PRIMARY KEY ({pk_list})"

        for uk in unique_keys:
            create_sql += f",\n    UNIQUE KEY `uk_{uk}` (`{uk}`)"

        create_sql += "\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;"

        print(create_sql)

    except Error as e:
        print(f"Error de base de datos: {e}")
    except ValueError as ve:
        print(f"Error: {ve}")
    finally:
        if 'conexion' in locals() and conexion.is_connected():
            cursor.close()
            conexion.close()

# === Ejemplo de uso ===
if __name__ == "__main__":
    generar_create_table(
        table_name='orden'
    )