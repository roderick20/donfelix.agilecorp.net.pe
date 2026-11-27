import pymssql
import mysql.connector
from mysql.connector import Error

def getClienteMssql():
    try:
        conn = pymssql.connect(
            server='sql5111.site4now.net',
            user='db_a9d155_ecomisti_admin',
            password='Pass2025',
            database='db_a9d155_ecomisti',
            port=1433,
            as_dict=True
        )
        cursor = conn.cursor()
        cursor.execute("""
            SELECT [PersoneriaID]
                 ,[NroIdentidad]
                 ,[GrupoPersoneria]
                 ,[Personeria]
                 ,[NombreComercial]      
            FROM [dbo].[Personeria] 
            WHERE [Personeria] <> ''
        """)
        # Leer todos los resultados ANTES de cerrar la conexión
        rows = cursor.fetchall()
        return rows  # Devuelve los datos, no el cursor

    except Exception as e:
        print("Error:", e)
        return []  # o raise si prefieres propagar la excepción

    finally:
        #if conn and conn.is_connected():
        conn.close()  # Ahora es seguro cerrar
#---------------------------------------------------------------------
def getDireccionMssql():
    try:
        conn = pymssql.connect(
            server='sql5111.site4now.net',
            user='db_a9d155_ecomisti_admin',
            password='Pass2025',
            database='db_a9d155_ecomisti',
            port=1433,
            as_dict=True
        )
        cursor = conn.cursor()
        cursor.execute("""
SELECT [PersoneriaID]
      ,[UbicacionID]
      ,[Direccion]   
FROM [dbo].[PersoneriaDireccion] WHERE [Direccion] <> '' AND [UbicacionID] <> '000000'
        """)
        # Leer todos los resultados ANTES de cerrar la conexión
        rows = cursor.fetchall()
        return rows  # Devuelve los datos, no el cursor

    except Exception as e:
        print("Error:", e)
        return []  # o raise si prefieres propagar la excepción

    finally:
        #if conn and conn.is_connected():
        conn.close()  # Ahora es seguro cerrar
#---------------------------------------------------------------------
def insertMySql(razon_social, nombre_comercial, tipo_doc, numero_doc, personeria_tipo):
    connection = None
    cursor = None
    try:
        connection = mysql.connector.connect(
            host='155.117.43.66',
            database='ecomisti',
            user='uecomisti',
            password='Aladino?09'
        )

        if connection.is_connected():
            cursor = connection.cursor()

            query = """
                INSERT INTO personeria (
                    razon_social, nombre_comercial, tipo_doc, numero_doc, personeria_tipo,
                    creado_por, contacto, telefono, email, cuenta_detraccion, cuenta_cci
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            datos = (razon_social, nombre_comercial, tipo_doc, numero_doc, personeria_tipo, 1, '', '', '', '', '')

            cursor.execute(query, datos)
            connection.commit()

            new_id = cursor.lastrowid
            print(f"Registro insertado exitosamente. ID del nuevo registro: {new_id}")
            return new_id  # ✅ ¡Esto es lo que faltaba!

    except Error as e:
        print("Error al insertar en MySQL:", e)
        if connection and connection.is_connected():
            connection.rollback()
        return None  # o podrías lanzar la excepción si prefieres

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
#---------------------------------------------------------------------
def insertDireccionMySql(personeria_id, direccion, ubigeo):
    connection = None
    cursor = None
    try:
        connection = mysql.connector.connect(
            host='155.117.43.66',
            database='ecomisti',
            user='uecomisti',
            password='Aladino?09'
        )

        if connection.is_connected():
            cursor = connection.cursor()

            query = """
                INSERT INTO personeria_direccion (personeria_id, direccion, departamento, provincia, ciudad, ubigeo, creado_por ) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            datos = (personeria_id, direccion, '','','', ubigeo, 1)

            cursor.execute(query, datos)
            connection.commit()

            new_id = cursor.lastrowid
            print(f"Registro insertado exitosamente. ID del nuevo registro: {new_id}")
            return new_id  # ✅ ¡Esto es lo que faltaba!

    except Error as e:
        print("Error al insertar en MySQL:", e)
        if connection and connection.is_connected():
            connection.rollback()
        return None  # o podrías lanzar la excepción si prefieres

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
#---------------------------------------------------------------------
# Uso
clientes = getClienteMssql()
direccion = getDireccionMssql()

for row in clientes:
    PersoneriaID = row['PersoneriaID']
    resultado = next((c for c in direccion if c['PersoneriaID'] == PersoneriaID), None)

    grupo = (row.get('GrupoPersoneria') or '').strip()
    codigo = '1' if grupo == '101000' else '2'
    personeria_id = insertMySql(row['Personeria'].strip(), row['NombreComercial'].strip(), 6, row['NroIdentidad'].strip(), codigo)

    if resultado != None:
        insertDireccionMySql(personeria_id, resultado['Direccion'].strip(), resultado['UbicacionID'].strip())

