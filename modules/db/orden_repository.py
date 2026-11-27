from ast import stmt
from flask import session
from util.database import row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime, date
from sqlalchemy.orm import selectinload
from sqlalchemy import select, func
from modules.db.models import db,  Orden, OrdenServicio, Personeria, OrdenProducto, Operacion, OperacionDetalle, SerieCorrelativo
from flask import jsonify


class OrdenRepository:

    @staticmethod
    def get_by_personeria(personeria_uniqueid):

        stmt =  select(Personeria).where(Personeria.uniqueid == personeria_uniqueid)
        personeria = db.session.execute(stmt).scalar_one_or_none() 

        stmt =  select(Orden).where(Orden.transportista_id == personeria.id, Orden.facturado == False)
        return db.session.execute(stmt).scalars().all() 
    
    @staticmethod
    def get_orden_by_uniqueid(uniqueid):
        stmt = ( select(Orden)
            .where(Orden.uniqueid == uniqueid)
            .options(
                selectinload(Orden.transportista).selectinload(Personeria.direcciones)
            ))
        return db.session.execute(stmt).scalar() 
    
    @staticmethod
    def get_orden_by_id(id):
        stmt = ( select(Orden)
            .where(Orden.id == id)
            .options(
                selectinload(Orden.transportista).selectinload(Personeria.direcciones)
            ))
        return db.session.execute(stmt).scalar()

   
    @staticmethod
    def get_ordenservice_by_ordern_uniqueid(uniqueid):

        stmt = ( select(OrdenServicio)
                .options(
                    selectinload(OrdenServicio.cliente),
                    selectinload(OrdenServicio.cliente_direccion)
                )).order_by(OrdenServicio.id.desc())
        
        data = list(db.session.execute(stmt).scalars())
        orden_servicio = [row_to_dict(row) for row in data]
         
        return sqlalchemy_obj_to_dict(orden_servicio )
    
    @staticmethod
    def get_ordenservice_by_uniqueid_pdf(uniqueid):
        # Paso 1: Obtener el servicio por uniqueid
        stmt1 = select(OrdenServicio).where(OrdenServicio.uniqueid == uniqueid)
        servicio = db.session.execute(stmt1).scalar()
        
        if not servicio:
            return []

        # Paso 2: Buscar todos los servicios que coincidan con los criterios
        stmt2 = (
            select(OrdenServicio)
            .where(
                OrdenServicio.orden_id == servicio.orden_id,
                OrdenServicio.cliente_id == servicio.cliente_id,
                OrdenServicio.cliente_direccion_id == servicio.cliente_direccion_id,
                OrdenServicio.metodo == servicio.metodo
            )
            .options(
                selectinload(OrdenServicio.cliente),
                selectinload(OrdenServicio.cliente_direccion)
            )
        )
        return list(db.session.execute(stmt2).scalars())

        
    @staticmethod
    def cerrar_addproducto(form_data):
        try :
            orden = Orden.query.filter_by(uniqueid=form_data.get('uniqueid', '').strip()).first()

            nuevo_item = OrdenProducto(
                producto_id=form_data.get('producto_id', '').strip(),
                cantidad=form_data.get('cantidad', '').strip(),
                creado_por=1,
                orden_id=orden.id
            )
            db.session.add(nuevo_item)
            db.session.commit()

          

            return { "success": True, "data": nuevo_item.uniqueid }

        except Exception as error:
            print(error)
            return { "success": False, "error": str(error) }
        
    @staticmethod
    def cerrar_deleteproducto(form_data):
        try :

            ordenproducto = OrdenProducto.query.filter_by(uniqueid=form_data.get('uniqueid', '').strip()).first()
            db.session.delete(ordenproducto)
            db.session.commit()

        except Exception as error:
            print(error)
            return { "success": False, "error": str(error) }
        
        
    @staticmethod
    def get_table(request):
        print('get_table')
        try:
            # Obtener y limpiar parámetros DataTables
            draw = int(request.get('draw', 1))
            start = int(request.get('start', 0))
            length = int(request.get('length', 10))
            search_value = request.get('search', '').strip()

            # Contar total sin filtro
            total_records = db.session.scalar(select(func.count()).select_from(Orden))

            stmt = ( select(Orden)
                .options(
                    selectinload(Orden.transportista).selectinload(Personeria.direcciones)
                )).order_by(Orden.id.desc()).offset(start).limit(length) 
            
            if search_value:
                stmt = stmt.where(
                    (Orden.ticket.like(f"%{search_value}%")) |
                    (Orden.transportista.razon_social.like(f"%{search_value}%"))
                )
            
            data = list(db.session.execute(stmt).scalars())
            ordenes = [row_to_dict(row) for row in data]

            return {
                "draw": draw,
                "recordsTotal": total_records,
                "recordsFiltered": len(ordenes),
                "data": sqlalchemy_obj_to_dict(ordenes, max_depth=1)
            }

        except Exception as error:
            print("Error en TareaModel.create:", error)
            return {"success": False, "error": str(error)}


    @staticmethod
    def generar_factura(form_data):
        try :
            header = form_data.get('header', {})
            productos = form_data.get('productos', [])
            tickets = form_data.get('tickets', "")  # cadena como "123,456,789"



            stmt = select(Personeria).where(Personeria.uniqueid ==  header['personeria_id'])           
            personeria = db.session.execute(stmt).scalar() 

            stmt = select(SerieCorrelativo).where(SerieCorrelativo.id ==  1)           
            serie_correlativo = db.session.execute(stmt).scalar() 
            serie_correlativo.correlativo += 1
            db.session.commit()

            fecha = date.today()
            hora_actual = datetime.now().time()

            mto_imp_venta = float(header['total'])
            precio_sin_igv = round(mto_imp_venta/ (1 + 0.18), 2)
            mto_igv = round(mto_imp_venta - precio_sin_igv, 2)

            


            nuevo_item = Operacion(

                serie_id = 1, # Venta
                correlativo = serie_correlativo.correlativo, # Factura
                fecha_emision = datetime.combine(fecha, hora_actual),

                fecha_vencimiento = (header['fecha_vencimiento'] or fecha),

                forma_pago = header['forma_pago'],
                tipo_moneda = 1,# Soles    
                personeria_id = personeria.id,

                mto_oper_gravadas =  precio_sin_igv,
                mto_igv = mto_igv,
                mto_imp_venta =  mto_imp_venta,

                creado_por=1,
                
            )
            
            db.session.add(nuevo_item)
            db.session.commit()

            for item in productos:
                print(item.get('id'))
               
                
                nuevo_detalle = OperacionDetalle(
                    operacion_id=nuevo_item.id,
                    producto_id=item.get('id'),
                    cantidad=item.get('quantity'),
                    precio=float(item.get('subtotal')) / float(item.get('quantity')),
                    total=item.get('subtotal'),
                    creado_por=1,
                )
                db.session.add(nuevo_detalle)
                db.session.commit()

            if tickets:
                if isinstance(tickets, str):
                    # Dividir y convertir a enteros
                    orden_ids = [int(x.strip()) for x in tickets.split(',') if x.strip()]
                elif isinstance(tickets, list):
                    orden_ids = [int(x) for x in tickets]
                else:
                    orden_ids = [int(tickets)]  # en caso de un solo número

            ordenes = db.session.query(Orden).filter(Orden.id.in_(orden_ids)).all()
            for orden in ordenes:
                orden.facturado = True
                orden.operacion_id = nuevo_item.id
                db.session.commit()



        except Exception as error:
            print(error)
            return { "success": False, "error": str(error) }