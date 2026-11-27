from ast import stmt
from flask import session
from util.database import row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select, delete, update, func
from flask import jsonify
from sqlalchemy.orm import aliased
from modules.db.models import db,  ProductoPrecioDetalle, ProductoPrecio, Producto, ProductoUnidad, ProductoGrupo  # ← Ajusta según tu estructura
from decimal import Decimal, InvalidOperation

class ProductoPrecioDetalleRepository:

    @staticmethod
    def get_all():
        stmt = select(ProductoPrecioDetalle).order_by(ProductoPrecioDetalle.id)
        return db.session.execute(stmt).scalars().all()
    
    def get_productos_con_precio_o_no(uniqueid):

        stmt = select(ProductoPrecio).where(ProductoPrecio.uniqueid == uniqueid)
        producto_precio = db.session.execute(stmt).scalar_one_or_none()
        
        # Alias para el detalle de esta lista específica
        DetalleAlias = aliased(ProductoPrecioDetalle)

        query = (
            db.session.query(
                Producto.id,
                Producto.uniqueid,
                Producto.nombre,
                Producto.codigo,
                ProductoGrupo.nombre.label('grupo_nombre'),  # ← ¡Nuevo!
                DetalleAlias.precio_soles,
                DetalleAlias.id.isnot(None).label('tiene_precio'),
                # ¿Es nuevo? (nunca apareció en otra lista de precios)
                ~db.session.query(ProductoPrecioDetalle)
                .filter(
                    ProductoPrecioDetalle.producto_id == Producto.id,
                    ProductoPrecioDetalle.producto_precio_id != producto_precio.id
                )
                .exists()
                .label('es_nuevo')
            )
            .outerjoin(ProductoGrupo, Producto.producto_grupo_id == ProductoGrupo.id)  # ← JOIN al grupo
            .outerjoin(
                DetalleAlias,
                (DetalleAlias.producto_id == Producto.id) & (DetalleAlias.producto_precio_id == producto_precio.id)
            )
            .order_by(ProductoGrupo.nombre, Producto.nombre)
        )

        return query.all()
    
    @staticmethod
    def get_by_producto_precio_uniqueid(uniqueid: str):

        stmt = select(ProductoPrecio).where(ProductoPrecio.uniqueid == uniqueid)
        producto_precio = db.session.execute(stmt).scalar_one_or_none()
        
        stmt = select(ProductoPrecioDetalle).where(ProductoPrecioDetalle.producto_precio_id == producto_precio.id)
        return db.session.execute(stmt).scalars().all() 

    @staticmethod
    def get_by_id(item_id: int):
        try:
            stmt = select(ProductoPrecioDetalle).where(ProductoPrecioDetalle.id == item_id)
            result = db.session.execute(stmt).scalar_one_or_none()
            if result:
                return {"success": True, "data": result}
            else:
                return {"success": False, "error": "Registro no encontrado."}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def get_by_uniqueid(uniqueid: str):
        try:
            if not uniqueid or len(uniqueid) != 36:
                return {"success": False, "error": "El 'uniqueid' debe ser un UUID válido de 36 caracteres."}

            stmt = select(ProductoPrecioDetalle).where(ProductoPrecioDetalle.uniqueid == uniqueid)
            result = db.session.execute(stmt).scalar_one_or_none()

            if result:
                return {"success": True, "data": result}
            else:
                return {"success": False, "error": "Registro no encontrado."}
        except Exception as error:
            return {"success": False, "error": str(error)}

    @staticmethod
    def create(form_data):
        try:
            print(form_data)
            # Validaciones básicas (opcional pero recomendado)
            producto_precio_uniqueid = form_data.get('producto_precio_uniqueid')
            if not producto_precio_uniqueid:
                return {"success": False, "error": "El campo 'producto_precio_uniqueid' es obligatorio."}
            
            stmt = select(ProductoPrecio).where(ProductoPrecio.uniqueid == producto_precio_uniqueid)
            producto_precio = db.session.execute(stmt).scalar_one_or_none()
            #---------------------------------------------------------------------------------------------

            stmt = select(Producto).where(Producto.uniqueid == form_data.get('producto_uniqueid'))
            producto = db.session.execute(stmt).scalar_one_or_none()
            #---------------------------------------------------------------------------------------------

            stmt = select(ProductoUnidad).where(ProductoUnidad.uniqueid == form_data.get('unidad_uniqueid'))
            unidad = db.session.execute(stmt).scalar_one_or_none()
            #---------------------------------------------------------------------------------------------

            nuevo_item = ProductoPrecioDetalle(
                producto_id=producto.id if producto else None,
                producto_precio_id=producto_precio.id,
                producto_unidad_id=unidad.id if unidad else None,
                precio_soles=form_data.get('precio_soles'),
                precio_dolar=form_data.get('precio_dolar'),
                habilitado=True, #bool(form_data.get('habilitado', True)),
                creado_por=form_data.get('creado_por', 1),  # o usa session['user_id']
            )
            db.session.add(nuevo_item)
            db.session.commit()
            return {"success": True, "data": nuevo_item}
        except Exception as error:
            db.session.rollback()
            return {"success": False, "error": str(error)}

    @staticmethod
    def update(item_id: int, form_data):
        try:
            stmt = select(ProductoPrecioDetalle).where(ProductoPrecioDetalle.id == item_id)
            item = db.session.execute(stmt).scalar_one_or_none()
            if not item:
                return {"success": False, "error": "Registro no encontrado."}

            # Actualizar campos permitidos
            if 'producto_id' in form_data:
                item.producto_id = form_data['producto_id'] or None
            if 'producto_precio_id' in form_data:
                item.producto_precio_id = form_data['producto_precio_id']
            if 'producto_unidad_id' in form_data:
                item.producto_unidad_id = form_data['producto_unidad_id'] or None
            if 'precio_soles' in form_data:
                item.precio_soles = form_data['precio_soles']
            if 'precio_dolar' in form_data:
                item.precio_dolar = form_data['precio_dolar']
            if 'habilitado' in form_data:
                item.habilitado = bool(form_data['habilitado'])

            item.modificado_por = form_data.get('modificado_por', 1)

            db.session.commit()
            return {"success": True, "data": item}
        except Exception as error:
            db.session.rollback()
            return {"success": False, "error": str(error)}

    @staticmethod
    def update_grupo(uniqueid, form):
        stmt = select(ProductoPrecio).where(ProductoPrecio.uniqueid == uniqueid)
        producto_precio = db.session.execute(stmt).scalar_one_or_none()
        print(producto_precio)
        

        for key, valor in form.items():
            if key.startswith('precios[') and key.endswith(']'):
                prod_uniqueid = key[8:-1]  # extrae lo dentro de [ ]
                stmt = select(Producto).where(Producto.uniqueid == prod_uniqueid)
                producto = db.session.execute(stmt).scalar_one_or_none()
                if not producto:
                    continue

                if not valor.strip():
                    stmt = select(ProductoPrecioDetalle).where(ProductoPrecioDetalle.producto_precio_id==producto_precio.id,
                        ProductoPrecioDetalle.producto_id==producto.id)
                    detalle = db.session.execute(stmt).scalar_one_or_none()

                    if detalle:
                        db.session.delete(detalle)
                    continue

                try:
                    precio_num = Decimal(valor)
                    if precio_num < 0:
                        continue  # o manejar error
                except InvalidOperation:
                    continue  # ignorar valores inválidos

                # Buscar producto por uniqueid
                

                # Buscar o crear detalle
                stmt = select(ProductoPrecioDetalle).where(ProductoPrecioDetalle.producto_precio_id==producto_precio.id,
                        ProductoPrecioDetalle.producto_id==producto.id)
                detalle = db.session.execute(stmt).scalar_one_or_none()
                
                

                if detalle:
                    detalle.precio_soles = precio_num
                else:
                    detalle = ProductoPrecioDetalle(
                        producto_precio_id=producto_precio.id,
                        producto_id=producto.id,
                        precio_soles=precio_num
                    )
                    db.session.add(detalle)

        db.session.commit()

    @staticmethod
    def delete(item_id: int):
        try:
            stmt = delete(ProductoPrecioDetalle).where(ProductoPrecioDetalle.id == item_id)
            result = db.session.execute(stmt)
            if result.rowcount == 0:
                return {"success": False, "error": "Registro no encontrado."}

            db.session.commit()
            return {"success": True, "message": "Eliminado correctamente."}
        except Exception as error:
            db.session.rollback()
            return {"success": False, "error": str(error)}