from ast import stmt
from flask import session
from util.database import row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select, func
from flask import jsonify
from modules.db.models import db, Producto, ProductoPrecioDetalle

class ProductoRepository:
        
    @staticmethod
    def get_all():
        stmt = ( select(Producto)           
            .options(
                selectinload(Producto.unidad),
                selectinload(Producto.grupo)
            ))
        return db.session.execute(stmt).scalars().all() 
    
    # services.py o en tu ruta


   