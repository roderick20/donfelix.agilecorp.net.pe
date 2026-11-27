from ast import stmt
from flask import session
from util.database import row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select, delete, update, func
from flask import jsonify

from modules.db.models import db, ProductoPrecio

class ProductoPrecioRepository:
        
    @staticmethod
    def get_all():
        stmt = select(ProductoPrecio).order_by(ProductoPrecio.id)            
        return db.session.execute(stmt).scalars().all() 
    

    
    @staticmethod
    def get_by_id(item_id: int):
        try:
            stmt = select(ProductoPrecio).where(ProductoPrecio.id == item_id)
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

            stmt = select(ProductoPrecio).where(ProductoPrecio.uniqueid == uniqueid)
            result = db.session.execute(stmt).scalar_one_or_none()
            
            if result:
                return {"success": True, "data": result}
            else:
                return {"success": False, "error": "Registro no encontrado."}
        except Exception as error:
            #current_app.logger.error(f"Error al obtener ProductoPrecio por uniqueid: {error}")
            return {"success": False, "error": str(error)}
   
    @staticmethod
    def create(form_data):
        try :
            nuevo_item = ProductoPrecio(
                nombre=form_data.get('nombre', '').strip(),
                creado_por=1,
            )
            db.session.add(nuevo_item)
            db.session.commit()
            return { "success": True, "data": nuevo_item }
        except Exception as error:
            db.session.rollback()
            return { "success": False, "error": str(error) }
        
    @staticmethod
    def update(item_id: int, form_data):
        try:
            stmt = select(ProductoPrecio).where(ProductoPrecio.id == item_id)
            item = db.session.execute(stmt).scalar_one_or_none()
            if not item:
                return {"success": False, "error": "Registro no encontrado."}

            nombre = form_data.get('nombre')
            if nombre is not None:
                item.nombre = nombre.strip()

            # Opcional: actualizar modificado_por
            item.modificado_por = form_data.get('modificado_por', 1)
            # SQLAlchemy 2.0: el campo `modificado` se actualiza automáticamente por el trigger de la DB
            # o puedes forzarlo con: item.modificado = datetime.utcnow()

            db.session.commit()
            return {"success": True, "data": item}
        except Exception as error:
            db.session.rollback()
            #current_app.logger.error(f"Error al actualizar ProductoPrecio: {error}")
            return {"success": False, "error": str(error)}

    @staticmethod
    def delete(item_id: int):
        try:
            # Verificar si existen detalles asociados (opcional, según reglas de negocio)
            from models import ProductoPrecioDetalle  # ajusta la ruta
            stmt_check = select(ProductoPrecioDetalle).where(
                ProductoPrecioDetalle.producto_precio_id == item_id
            )
            tiene_detalles = db.session.execute(stmt_check).first()
            if tiene_detalles:
                return {"success": False, "error": "No se puede eliminar: existen registros relacionados."}

            stmt = delete(ProductoPrecio).where(ProductoPrecio.id == item_id)
            result = db.session.execute(stmt)
            if result.rowcount == 0:
                return {"success": False, "error": "Registro no encontrado."}
            
            db.session.commit()
            return {"success": True, "message": "Eliminado correctamente."}
        except Exception as error:
            db.session.rollback()
            #current_app.logger.error(f"Error al eliminar ProductoPrecio: {error}")
            return {"success": False, "error": str(error)}