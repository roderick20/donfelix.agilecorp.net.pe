from ast import stmt
from flask import session
from util.database import db, row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select, func
from modules.db.models import db, Orden, Personeria, OrdenServicio, OrdenProducto
from flask import jsonify


class OrdenModel:

    #estado => 1 borrador, 2 enviado, 3 activo, 4 cerrado

    @staticmethod
    def getProductoGrupo():
        query = 'SELECT [GrupoID],[Descripcion] FROM [dbo].[ProductoGrupo]'
        data_result =  db.query(query)
        data_dict = [row._asdict() for row in data_result] if data_result else []
        return data_dict
    
    @staticmethod
    def enviar(uniqueid):
        query = 'UPDATE orden SET estado = 2 WHERE uniqueid = %s'
        result =  db.execute(query,(uniqueid,))
        return result
    
    @staticmethod
    def getProductos():
        query = 'SELECT [ProductoID],[Descripcion],[GrupoID] FROM [dbo].[Producto]'
        data_result =  db.query(query)
        data_dict = [row._asdict() for row in data_result] if data_result else []
        return data_dict

    @staticmethod
    def delete(servicioUniqueId):
        try :
            query = '''
                DELETE FROM orden WHERE uniqueid = %s;
            '''
            data = db.execute(query, ( servicioUniqueId,  ))
            print(data)
            return { "success": True, "data": data }
        except Exception as error:
            print(error)
            return { "success": False, "error": str(error) }
    
    @staticmethod
    def servicio_delete(servicioUniqueId):
        try :
            query = '''
                DELETE FROM orden_servicio WHERE unique = %s;
            '''
            data = db.execute(query, ( servicioUniqueId,  ))
            print(data)
            return { "success": True, "data": data }
        except Exception as error:
            print(error)
            return { "success": False, "error": str(error) }
        
    @staticmethod
    def update_ticket_to_orden(ticket, uniqueid):
        try :
            query = '''
                UPDATE `orden` SET
                    `fecha_recepcion` = %s,  
                    `hora_ingreso` = %s,  
                    `hora_salida` = %s,

                    `guia_remision` = %s,  
                    `guia_transportista` = %s,  

                    `placa_tracto_servicio` = %s,
                    `placa_carreta_servicio` = %s,
                    `conductor_nombre` = %s,

                    `peso_final` = %s,
                    `peso_neto` = %s,
                    `peso_inicial` = %s,
                    `ticket` = %s
                    WHERE uniqueid = %s;
            '''
            data = db.execute(query, ( ticket.Fechai, ticket.Horai, ticket.Horas, 
                                       ticket.Observacion, ticket.guia,
                                       ticket.Placa, ticket.carreta, ticket.Conductor, 
                                       ticket.Pesos, ticket.Neto, ticket.Pesoi, ticket.NroSalida, uniqueid  ))
            print(data)
            return { "success": True, "data": data }
        except Exception as error:
            print(error)
            return { "success": False, "error": str(error) }
    
    
    @staticmethod
    def searchPersoneria(search):
        searchTerm = f'%{search}%'
        query = 'SELECT [PersoneriaID], [Personeria] FROM [dbo].[Personeria] WHERE [Personeria] LIKE %s'
       
        data_result =  db.query(query,(searchTerm, ))
        data_dict = [row._asdict() for row in data_result] if data_result else []
        return data_dict
    
    @staticmethod
    def get_placa_personeria_id(PersoneriaID):
        query = 'SELECT [Placa] ,[Carreta] FROM [dbo].[PersoneriaVehiculo] WHERE [PersoneriaID] =  %s'       
        data_result =  db.query(query,(PersoneriaID, ))
        data_dict = [row._asdict() for row in data_result] if data_result else []
        return data_dict
    
    @staticmethod
    def get_direccion_personeria_id(PersoneriaID):
        query = '''SELECT pd.[DireccionID], u.[ubicacion], pd.[Direccion]     
                    FROM [dbo].[PersoneriaDireccion] pd
                    LEFT JOIN [dbo].[UBICACIONES] u ON pd.[UbicacionID] = u.[idubicacion]
                    WHERE pd.PersoneriaID = %s'''      
        data_result =  db.query(query,(PersoneriaID, ))
        data_dict = [row._asdict() for row in data_result] if data_result else []
        return data_dict
    
    @staticmethod
    def create(form_data):
        try :
            user_id = session.get('user_id')
            values = {
            'fecha_programacion' :  form_data.get('fecha_programacion', '').strip(),
            'transportista_id' :  user_id,
            'placa_tracto_servicio' :  form_data.get('placa_tracto_servicio', '').strip(),
            'placa_carreta_servicio' : form_data.get('placa_carreta_servicio', '').strip(),
            'transportista_servicio_id' :  form_data.get('transportista_servicio_id', '').strip(),
            'conductor_licencia' :  form_data.get('conductor_licencia', '').strip(),
            'conductor_nombre' :  form_data.get('conductor_nombre', '').strip(),
            'estado' : 1,
            'creado_por' : user_id
            }

            print(values)

            query = '''
                INSERT INTO orden
                (fecha_programacion, 
                transportista_id, placa_tracto_servicio, placa_carreta_servicio, 
                transportista_servicio_id,  
                conductor_licencia, conductor_nombre, estado, creado_por)
                VALUES 
                (%(fecha_programacion)s, 
                %(transportista_id)s, %(placa_tracto_servicio)s, %(placa_carreta_servicio)s, 
                %(transportista_servicio_id)s,
                %(conductor_licencia)s, %(conductor_nombre)s, %(estado)s, %(creado_por)s);
            '''
            data = db.execute(query, ( values ))
            print(data)
            return { "success": True, "data": data }
        except Exception as error:
            print(error)
            return { "success": False, "error": str(error) }

    @staticmethod
    def addservice(form_data):
        try :
            print(form_data)

            uniqueid = form_data.get('uniqueid', '').strip()
            query = 'SELECT * FROM orden WHERE uniqueid = %s'
            result =  db.query(query,(uniqueid,))

            print(result[0].id)

            user_id = session.get('user_id')
            values = {
            'guia_remision' :  form_data.get('guia_remision', '').strip(),
            'guia_transportista' :  form_data.get('guia_transportista', '').strip(),
            'peso' : form_data.get('peso', '').strip(),
            'volumen' :  form_data.get('volumen', '').strip(),
            'codigo' :  form_data.get('codigo', '').strip(),
            'descripcion' :  form_data.get('descripcion', '').strip(),
            'creado_por' : user_id,
            'orden_id': result[0].id,
            'cliente_id':  form_data.get('cliente_id', '').strip(),
            'cliente_direccion_id':  form_data.get('cliente_direccion_id', '').strip(),
            'manifiesto_codigo':  form_data.get('manifiesto_codigo', '').strip(),
            
            }


            query = '''
                INSERT INTO orden_servicio
                (guia_remision, 
                guia_transportista, peso, volumen, 
                codigo,  
                descripcion, orden_id, creado_por, cliente_id, cliente_direccion_id, manifiesto_codigo)
                VALUES 
                (%(guia_remision)s, 
                %(guia_transportista)s, %(peso)s, %(volumen)s, 
                %(codigo)s,
                %(descripcion)s, %(orden_id)s, %(creado_por)s, %(cliente_id)s, %(cliente_direccion_id)s, %(manifiesto_codigo)s);
            '''
            data = db.execute(query, ( values ))
            print(data)
            return { "success": True, "data": data }
        except Exception as error:
            print(error)
            return { "success": False, "error": str(error) }
        
    @staticmethod
    def addDireccion(form_data):
        print('addDireccion')
        try:

            query = """
                INSERT INTO personeria_direccion (personeria_id, direccion, ubigeo )                
                VALUES ( %(personeria_id)s, %(direccion)s, %(ubigeo)s );
            """
            params = {
                'personeria_id': form_data.get('PersoneriaID', '').strip(),
                'direccion': form_data.get('Direccion', '').strip(),
                'ubigeo': form_data.get('Ubigeo', '').strip()
            }

            db.execute(query, params)

            #-------------------------------------------------
            query = """
                SELECT id, direccion
                FROM personeria_direccion
                WHERE personeria_id =  %s
            """
            data = db.query(query,(form_data.get('PersoneriaID', '').strip(),))

            direcciones = [row_to_dict(row) for row in data]
            #------------------------------------------------
            if data:
                return {"success": True, "data": direcciones}
            else:
                return {"success": False, "error": "No se devolvió el ID del nuevo registro"}

        except Exception as error:
            print("Error en create_ruc:", error)
            return {"success": False, "error": str(error)}


    # @staticmethod
    # def get_table(request):
        try:
            # Obtener y limpiar parámetros DataTables
            draw = int(request.get('draw', 1))
            start = int(request.get('start', 0))
            length = int(request.get('length', 10))
            search_value = request.get('search', '').strip()

            # Construcción segura de la cláusula WHERE y parámetros
            where_clause = " "
        
            params = {'start': start, 'length': length}

            

            if search_value:
                where_clause = """
                     WHERE ( os.guia_remision LIKE %(search)s 
                       OR os.guia_transportista LIKE %(search)s )
                """
                params['search'] = f"%{search_value}%"
            
   

            # Query para contar total (con o sin búsqueda)
            count_query = f"""
                SELECT COUNT(*) AS TotalCount
                FROM orden os
                LEFT JOIN personeria tr ON os.transportista_id = tr.id
                {where_clause}
            """
          
            # Ejecutar count
            count_result = db.query(count_query, params)
            
            total_records = count_result[0].TotalCount if count_result else 0

            # Query principal con paginación
            data_query = f"""
SELECT 
                    os.`id`,
                    os.`uniqueid`,
                    os.`ticket`,
                    os.`estado`,
                    os.`facturado`,
                    DATE_FORMAT(os.`fecha_recepcion`, '%d-%m-%Y') AS fecha_recepcion,
                    DATE_FORMAT(os.`hora_ingreso`, '%H:%i') AS hora_ingreso,
                    DATE_FORMAT(os.`hora_salida`, '%H:%i') AS hora_salida,
                    os.`creado_por`,
                    os.`creado`,
                    os.`modificado_por`,
                    DATE_FORMAT(os.`fecha_programacion`, '%d-%m-%Y') AS fecha_programacion,
                    os.`modificado`,
                    os.`transportista_id`,
                    os.`placa_tracto`,
                    os.`placa_carreta`,    
                    os.`placa_tracto_servicio`,
                    os.`placa_carreta_servicio`,
                    tr.`razon_social` AS transportista
FROM orden os
LEFT JOIN personeria tr ON os.transportista_id = tr.id
{where_clause}
ORDER BY os.id DESC
LIMIT %(start)s, %(length)s;
            """

            data_result = db.query(data_query, params)

            data_dict = [row._asdict() for row in data_result] if data_result else []

            return {
                "draw": draw,
                "recordsTotal": total_records,
                "recordsFiltered": total_records,
                "data": data_dict
            }

        except Exception as error:
            print("Error en TareaModel.create:", error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_by_numero_doc(numero_doc):
        try:
            query = """
                SELECT * FROM personeria WHERE numero_doc = %s
            """
            personeria_rows = db.query(query, (numero_doc,))
            
            if len(personeria_rows) != 1:
                return {"success": False, "data": None, "error": "Personería no encontrada"}

            # Serializar la personería
            persona = row_to_dict(personeria_rows[0])

            # Obtener direcciones
            query_dir = """
                SELECT * FROM personeria_direccion WHERE personeria_id = %s
            """
            direcciones_rows = db.query(query_dir, (persona["id"],))
            
            # Serializar direcciones
            direcciones = [row_to_dict(row) for row in direcciones_rows]

            return {
                "success": True,
                "data": persona,
                "direcciones": direcciones  # 👈 nombre coherente
            }

        except Exception as error:
            return {
                "success": False,
                "data": None,
                "error": str(error)
            }
        
    # @staticmethod
    # def get_by_numero_doc(numero_doc):
    #     try:
    #         query = """
    #             SELECT  *
    #             FROM personeria
    #             WHERE numero_doc =  %s
    #         """
    #         personeria = db.query(query,(numero_doc,))
    #         print(personeria)
    #         if len(personeria) == 1 :
    #             query = """
    #                 SELECT *
    #                 FROM personeria_direccion 
    #                 WHERE personeria_id =  %s
    #             """
    #             direcciones = db.query(query,(personeria[0].id,))
    #             print(direcciones)
    #             # personeria['direcciones'] = direcciones
    #             return { "success": True, "data": personeria, "direccion":direcciones }
    #     except Exception as error:
    #         return { "success": False, "data": [], "error": str(error) }   
        
    @staticmethod
    def get_ubicacion():
        try:
            query = """
                SELECT ubigeo1, dpto, prov, distrito FROM ubigeo
            """
            data = db.query(query)
            
            if data is None:
                return {"success": False, "error": "No se pudo obtener datos de ubicación"}
            
            # Usar sets para evitar duplicados
            departamentos_dict = {}
            provincias_dict = {}
            distritos = {}
            
            for row in data:
                codigo = row.ubigeo1.strip() if row.ubigeo1 else ''
                
                if len(codigo) == 6:
                    # Extraer códigos
                    dep_codigo = codigo[:2]      # Primeros 2 dígitos
                    prov_codigo = codigo[:4]     # Primeros 4 dígitos
                    
                    # Departamento (evitar duplicados)
                    if dep_codigo not in departamentos_dict:
                        nombre_dep = row.dpto.strip() if row.dpto else dep_codigo
                        departamentos_dict[dep_codigo] = {"id": dep_codigo, "nombre": nombre_dep}
                    
                    # Provincia (evitar duplicados)
                    if prov_codigo not in provincias_dict:
                        nombre_prov = row.prov.strip() if row.prov else prov_codigo
                        if dep_codigo not in provincias_dict:
                            provincias_dict[dep_codigo] = []
                        
                        # Verificar si ya existe esta provincia en el departamento
                        existe = any(p["id"] == prov_codigo for p in provincias_dict.get(dep_codigo, []))
                        if not existe:
                            if dep_codigo not in provincias_dict:
                                provincias_dict[dep_codigo] = []
                            provincias_dict[dep_codigo].append({"id": prov_codigo, "nombre": nombre_prov})
                    
                    # Distrito
                    nombre_dist = row.distrito.strip() if row.distrito else codigo
                    if prov_codigo not in distritos:
                        distritos[prov_codigo] = []
                    distritos[prov_codigo].append({"id": codigo, "nombre": nombre_dist})
            
            # Convertir el dict de departamentos a lista
            departamentos = list(departamentos_dict.values())
            
            datos_ubicacion = {
                "departamentos": departamentos,
                "provincias": provincias_dict,
                "distritos": distritos
            }
            
            return {"success": True, "data": datos_ubicacion}
            
        except Exception as error:
            return {"success": False, "error": str(error)}
        
    @staticmethod
    def create_ruc(razon_social, numero_doc, direccion, ubigeo):
        print('create_ruc')
        try:
            creado_por = session['user_id']

            query = """
                INSERT INTO personeria (
                    razon_social, nombre_comercial, tipo_doc, numero_doc, 
                    personeria_tipo
                )
                
                VALUES (
                    %(razon_social)s, %(nombre_comercial)s, %(tipo_doc)s, %(numero_doc)s,
                    %(personeria_tipo)s
                );
            """

            params = {
                'razon_social': razon_social,
                'nombre_comercial': razon_social,
                'tipo_doc': '6',
                'numero_doc': numero_doc,
                'personeria_tipo': '2'                
            }

            db.execute(query, params)
            #-------------------------------------------------
            query = """
                SELECT  *
                FROM personeria
                WHERE numero_doc =  %s
            """
            data = db.query(query,(numero_doc,))
            #------------------------------------------------
            query = """
                INSERT INTO personeria_direccion( personeria_id, direccion, ubigeo )
                
                VALUES ( %(personeria_id)s, %(direccion)s, %(ubigeo)s );
            """
            personeria_id = data[0].id
            params = {
                'personeria_id': personeria_id,
                'direccion': direccion,
                'ubigeo': ubigeo,
            }

            db.execute(query, params)

            #-------------------------------------------------
            query = """
                SELECT personeria_id, direccion, ubigeo
                FROM personeria_direccion 
                WHERE personeria_id =  %s
            """
            data = db.query(query,(personeria_id,))
            #------------------------------------------------
            if data:
                return {"success": True, "data": data, "PersoneriaID": personeria_id}
            else:
                return {"success": False, "error": "No se devolvió el ID del nuevo registro"}

        except Exception as error:
            print("Error en create_ruc:", error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def create_dni(razon_social, numero_doc):
        try:
            #razon_social = form_data.get('razon_social', '').strip()
            nombre_comercial =  ''# form_data.get('nombre_comercial', '').strip()
            tipo_doc = 1 #form_data.get('tipo_doc', '').strip()

            #numero_doc =  form_data.get('numero_doc', '').strip()
            personeria_tipo = 1 #form_data.get('personeria_tipo', '').strip()
            contacto =   ''#form_data.get('contacto', '').strip()
            telefono =  ''#form_data.get('telefono', '').strip()
            email =  ''# form_data.get('email', '').strip()
            cuenta_detraccion =  ''#form_data.get('cuenta_detraccion', '').strip()
            cuenta_cci =  ''#form_data.get('cuenta_cci', '').strip()

            direccion = ''
            ubigeo =  ''

            creado_por = session['user_id']
            query = """
                INSERT INTO personeria
                    (razon_social, nombre_comercial, tipo_doc, numero_doc,
                    personeria_tipo, contacto, telefono, email,
                    cuenta_detraccion, cuenta_cci, direccion, ubigeo, creado_por)
                VALUES( %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s, %s, %s)
            """
            data = db.execute(query, ( razon_social, nombre_comercial, tipo_doc, numero_doc,
                                       personeria_tipo, contacto, telefono, email,
                                       cuenta_detraccion, cuenta_cci, direccion, ubigeo, creado_por))
            return { "success": True, "data": data }
        except Exception as error:
            print(error)
            return { "success": False, "error": str(error) }

    # ============= MÉTODOS PARA MANEJO DE ARCHIVOS =============

    @staticmethod
    def get_files_by_orden_servicio(orden_servicio_uniqueid):
        """Obtener todos los archivos de una orden de servicio"""
        try:
            query = """
                SELECT
                    osf.id, osf.uniqueid, osf.archivo_nombre,
                    osf.ruta, osf.creado
                FROM orden_servicio_file osf
                INNER JOIN orden_servicio os ON osf.orden_service_id = os.id
                WHERE os.uniqueid = %s
                ORDER BY osf.creado DESC
            """
            data_result = db.query(query, (orden_servicio_uniqueid,))
            data_dict = [row._asdict() for row in data_result] if data_result else []
            return {"success": True, "data": data_dict}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error), "data": []}

    @staticmethod
    def save_file(orden_servicio_uniqueid, archivo_nombre, ruta):
        """Guardar información del archivo en la BD"""
        try:
            # Obtener el ID de la orden_servicio a partir del uniqueid
            query_get_id = "SELECT id FROM orden_servicio WHERE uniqueid = %s"
            result = db.query(query_get_id, (orden_servicio_uniqueid,))

            if not result or len(result) == 0:
                return {"success": False, "error": "Orden de servicio no encontrada"}

            orden_servicio_id = result[0].id
            user_id = session.get('user_id')

            query = """
                INSERT INTO orden_servicio_file
                (orden_service_id, archivo_nombre, ruta, creado_por)
                VALUES (%s, %s, %s, %s)
            """
            db.execute(query, (orden_servicio_id, archivo_nombre, ruta, user_id))
            return {"success": True}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_file_by_uniqueid(file_uniqueid):
        """Obtener información de un archivo por su uniqueid"""
        try:
            query = """
                SELECT id, uniqueid, archivo_nombre, ruta
                FROM orden_servicio_file
                WHERE uniqueid = %s
            """
            result = db.query(query, (file_uniqueid,))
            if result and len(result) > 0:
                data_dict = row_to_dict(result[0])
                return {"success": True, "data": data_dict}
            else:
                return {"success": False, "error": "Archivo no encontrado"}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    @staticmethod
    def delete_file(file_uniqueid):
        """Eliminar un archivo de la BD"""
        try:
            query = "DELETE FROM orden_servicio_file WHERE uniqueid = %s"
            db.execute(query, (file_uniqueid,))
            return {"success": True}
        except Exception as error:
            print(error)
            return {"success": False, "error": str(error)}

    # ============= MÉTODO PARA IMPORTAR EXCEL =============

    @staticmethod
    def import_excel_data(orden_uniqueid, excel_data):
        """Importar datos desde Excel"""
        try:
            # Obtener el ID de la orden a partir del uniqueid
            query_get_orden = "SELECT id FROM orden WHERE uniqueid = %s"
            orden_result = db.query(query_get_orden, (orden_uniqueid,))

            if not orden_result or len(orden_result) == 0:
                return {"success": False, "error": "Orden no encontrada"}

            orden_id = orden_result[0].id
            user_id = session.get('user_id')

            imported = 0
            errors = []

            for index, row in enumerate(excel_data, start=1):
                try:
                    # Extraer datos del Excel
                    ruc = str(row.get('RUC', '')).strip()
                    generador = str(row.get('GENERADOR', '')).strip()
                    direccion = str(row.get('DIRECCION', '')).strip()
                    basilea = str(row.get('BASILEA', '')).strip()
                    manifiesto = str(row.get('MANIFIESTO', '')).strip()
                    grt = str(row.get('GRT', '')).strip()  # Guía remisión transportista
                    grr = str(row.get('GRR', '')).strip()  # Guía remisión remitente
                    descripcion = str(row.get('Descripcion', '')).strip()
                    peso = row.get('PESO', 0)

                    # Validaciones básicas
                    if not ruc or not generador:
                        errors.append(f"Fila {index}: RUC o Generador vacío")
                        continue

                    # Buscar o crear la personería (generador)
                    query_personeria = "SELECT id FROM personeria WHERE numero_doc = %s"
                    personeria_result = db.query(query_personeria, (ruc,))

                    if personeria_result and len(personeria_result) > 0:
                        cliente_id = personeria_result[0].id
                    else:
                        # Crear nueva personería
                        query_insert_personeria = """
                            INSERT INTO personeria (razon_social, nombre_comercial, numero_doc, tipo_doc, personeria_tipo)
                            VALUES (%s, %s, %s, %s, %s)
                        """
                        db.execute(query_insert_personeria, (generador, generador, ruc, '6', '2'))

                        # Obtener el ID recién creado
                        personeria_result = db.query(query_personeria, (ruc,))
                        cliente_id = personeria_result[0].id

                    # Buscar o crear la dirección
                    cliente_direccion_id = None
                    if direccion:
                        query_direccion = """
                            SELECT id FROM personeria_direccion
                            WHERE personeria_id = %s AND direccion = %s
                        """
                        direccion_result = db.query(query_direccion, (cliente_id, direccion))

                        if direccion_result and len(direccion_result) > 0:
                            cliente_direccion_id = direccion_result[0].id
                        else:
                            # Crear nueva dirección
                            query_insert_direccion = """
                                INSERT INTO personeria_direccion (personeria_id, direccion)
                                VALUES (%s, %s)
                            """
                            db.execute(query_insert_direccion, (cliente_id, direccion))

                            # Obtener el ID recién creado
                            direccion_result = db.query(query_direccion, (cliente_id, direccion))
                            cliente_direccion_id = direccion_result[0].id

                    # Insertar el orden_servicio
                    query_insert_servicio = """
                        INSERT INTO orden_servicio
                        (orden_id, cliente_id, cliente_direccion_id, guia_remision, guia_transportista,
                         codigo, peso, descripcion, manifiesto_codigo, creado_por)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    db.execute(query_insert_servicio, (
                        orden_id, cliente_id, cliente_direccion_id,
                        grr, grt, basilea, peso, descripcion, manifiesto, user_id
                    ))

                    imported += 1

                except Exception as row_error:
                    error_msg = f"Fila {index}: {str(row_error)}"
                    errors.append(error_msg)
                    print(f"Error en fila {index}:", row_error)
                    continue

            return {
                "success": True,
                "imported": imported,
                "total": len(excel_data),
                "errors": errors
            }

        except Exception as error:
            print("Error en import_excel_data:", error)
            return {"success": False, "error": str(error)}
