from openpyxl import load_workbook
import mysql.connector

# Cargar el archivo
archivo = "INVENTARIO.xlsx"
wb = load_workbook(filename=archivo, read_only=True)  # read_only=True para mejor rendimiento




conexion = mysql.connector.connect(
    host="mysql5049.site4now.net",
    user="a9d155_donfeli",
    password="donfelix2025",
    database="db_a9d155_donfeli"
)
cursor = conexion.cursor()

# hoja = wb["unidades"]  
# datos = []
# for fila in hoja.iter_rows(min_row=2, values_only=True):
#     if fila[0] is not None:  # o if any(fila[:2])
#         datos.append((fila[0], fila[0])) 

# if datos:
#     query = """
#     INSERT INTO producto_unidad (nombre, abreviatura, creado_por)
#     VALUES (%s, %s, 1)                  
#     """
#     cursor.executemany(query, datos)
#     conexion.commit()

hoja = wb["productos"]  
cont = 1
for fila in hoja.iter_rows(min_row=2, values_only=True):
    if fila[0] is not None:  # o if any(fila[:2])
        try:
            query = """
                INSERT INTO producto
                    ( nombre, enlace, producto_grupo_id, codigo,
                    habilitado, producto_unidad_id, creado_por)
                SELECT 
                    %s, '', 4, '',
                    1, (SELECT id FROM producto_unidad WHERE nombre = %s), 1
            """
            cursor.execute(query, ( fila[2], fila[1]))
            producto_id = cursor.lastrowid

            query = """
                    INSERT INTO producto_precio
                        ( `producto_id`,`precio_soles`,`precio_dolar`,`unidad_medida_id`,`habilitado`,`lista_id`, creado_por)
                    VALUES 
                        ( %s, %s, 0, 1, 1, 1, 1)
                """
            precio_soles = (fila[6])
            data = cursor.execute(query, ( producto_id, precio_soles))
            conexion.commit()
        except Exception as error:
            print(error)
        print(cont)
        cont +=1
        
def limpiar_valor(valor):
    # Si es texto y empieza con '=', es una fórmula → ignorar o manejar
    if isinstance(valor, str) and valor.startswith('='):
        return 0  # o 0, o lanzar error
    try:
        return float(valor) if valor is not 0 else 0
    except (ValueError, TypeError):
        return 0