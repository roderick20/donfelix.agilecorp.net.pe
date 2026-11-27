import pymssql
import mysql.connector
from mysql.connector import Error

def getOrdenesMssql():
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
            SELECT [Id]
                ,[UniqueId]
                ,[Ticket]
                ,[FechaRecepcion]
                ,[HoraIngreso]
                ,[HoraSalida]
                ,[GuiaRemision]      
                ,[Created]
                ,[Author]
                ,[Modified]
                ,[Editor]
                ,[TransportistaId]
                ,[TransportistaPlacaId]
                ,[Placa_Tracto]
                ,[Placa_Carreta]
                ,[TRANSPORTISTA]
                ,[TransportistaServicioId]
                ,[Placa_TractoServicio]
                ,[Placa_CarretaServicio]
                ,[ConductorLicencia]
                ,[ConductorNombre]
                ,[PesoFInal]
                ,[Facturado]
                ,[PesoNeto]
                ,[Sede]
                ,[ProductoId]
                ,[PesoInicial]
                ,[Estado]
                ,[FechaProgramacion]
            FROM [dbo].[Orden]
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
def getOrdeneServicioMssql():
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
            SELECT [Id]
                ,[UniqueId]
                ,[Ubicacion]
                ,[Descripcion]
                ,[Codigo]
                ,[Peligrosidad]
                ,[Metodo]
                ,[Tratamiento]
                ,[Recipiente]
                ,[RecipienteMaterial]
                ,[Peso]
                ,[ManifiestoCodigo]
                ,[GuiaRemision]
                ,[GuiaTransportista]
                ,[ConstanciaNumero]
                ,[CertificadoNumero]
                ,[Observaciones]
                ,[Ticket]
                ,[ClienteId]
                ,[ClienteDireccionId]
                ,[Created]
                ,[Author]
                ,[Modified]
                ,[Editor]
                ,[Item]
                ,[Url]
                ,[Volumen]
                ,[Tipo]
                ,[ProductoId]
                ,[OrdenId]
            FROM [dbo].[OrdenServicio]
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
def insertOrdenMySql(orden):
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
                INSERT INTO orden (
                    ticket,  fecha_recepcion,  hora_ingreso,  hora_salida,  guia_remision,  transportista_id, 
                    transportista_placa_id, placa_tracto, placa_carreta, placa_tracto_servicio, conductor_licencia, conductor_nombre, 
                    facturado, peso_final, peso_neto, peso_inicial, sede, producto_id,  
                    estado,  fecha_programacion 
                ) VALUES (%s, %s, %s, %s, %s, %s, 
                          %s, %s, %s, %s, %s, %s, 
                          %s, %s, %s, %s, %s, %s, 
                          %s, %s)
            """
            datos = (orden['Ticket'],orden['FechaRecepcion'],orden['HoraIngreso'],orden['HoraSalida'],orden['GuiaRemision'],orden['TransportistaId'],  
                    orden['TransportistaPlacaId'],orden['Placa_Tracto'],orden['Placa_Carreta'],orden['Placa_CarretaServicio'],orden['ConductorLicencia'],orden['ConductorNombre']
                    ,orden['Facturado'], orden['PesoFInal'],orden['PesoNeto'],orden['PesoInicial'],orden['Sede'],orden['ProductoId']
                    ,orden['Estado'],orden['FechaProgramacion'] )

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
def insertOrdenServicioMySql(personeria_id, orden_service):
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
            # 
            query = """
                INSERT INTO orden_servicio (orden_id,ubicacion,descripcion,codigo,peligrosidad,metodo,
                tratamiento,recipiente,recipiente_material,peso,manifiesto_codigo,guia_remision,
                guia_transportista,constancia_numero,certificado_numero,observaciones,ticket,cliente_id,
                cliente_direccion_id,item,url,volumen,tipo,producto_id ) 
                VALUES (%s, %s, %s, %s, %s, %s, 
                %s, %s, %s, %s, %s, %s, 
                %s, %s, %s, %s, %s, %s, 
                %s, %s, %s, %s, %s, %s)
            """
            datos = (id,orden_service['Ubicacion'],orden_service['Descripcion'],orden_service['Codigo'],orden_service['Peligrosidad'],orden_service['Metodo'],
                    orden_service['Tratamiento'],orden_service['Recipiente'],orden_service['RecipienteMaterial'],orden_service['Peso'],orden_service['ManifiestoCodigo'],orden_service['GuiaRemision'],
                    orden_service['GuiaTransportista'],orden_service['ConstanciaNumero'],orden_service['CertificadoNumero'],orden_service['Observaciones'],orden_service['Ticket'],orden_service['ClienteId'],
                    orden_service['ClienteDireccionId'],orden_service['Item'],orden_service['Url'],orden_service['Volumen'],orden_service['Tipo'],orden_service['ProductoId'])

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
#----------------------------------------------------------------------------------
def getClienteMySql():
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
            cursor = connection.cursor(dictionary=True)

            cursor.execute("SELECT * FROM personeria ")

            rows = cursor.fetchall()
            return rows  # Devuelve los datos, no el cursor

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
ordenes = getOrdenesMssql()
##ordernes_servicio = getOrdeneServicioMssql()
clientesMssql = getClienteMssql()

clientesMySQL = getClienteMySql()
#print(clientesMySQL)

for orden in ordenes:
    if orden != None:
        
        cliente_mssql = next((c for c in clientesMssql if c['PersoneriaID'] == orden['TransportistaId']), None)
        print(cliente_mssql)
        if cliente_mssql != None:
            cliente_mysql = next((c for c in clientesMySQL if c['numero_doc'] == cliente_mssql['NroIdentidad']), None)
            print(cliente_mysql)
            if cliente_mysql != None:
                orden['TransportistaId'] = cliente_mysql['id']
            print(orden)
            orden_mssql = insertOrdenMySql(orden)
        else:
            insertOrdenMySql(orden)
    #     
    #     if resultado2 != None:
    #         print(resultado2)
    #     else:


    # orden_mssql = insertOrdenMySql(orden)
    # orden_id = orden['Id']

    # if resultado != None:
    #     insertOrdenServicioMySql(orden_id, resultado)

