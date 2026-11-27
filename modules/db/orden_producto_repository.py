from ast import stmt
from flask import session
from util.database import row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select, func
from modules.db.models import db,  Orden, OrdenProducto, Producto
from flask import jsonify


class OrdenProductoRepository:

   
    # @staticmethod
    # def get_by_orden_ids(ids: list):
    #     stmt =  select(OrdenProducto).options(
    #                 selectinload(OrdenProducto.producto).selectinload(OrdenProducto.producto.grupo),
    #                 selectinload(OrdenProducto.orden)
    #             ).where(OrdenProducto.orden_id.in_(ids))
    #     return db.session.execute(stmt).scalars().all() 
    
    @staticmethod
    def get_by_orden_ids(ids: list):
        stmt = select(OrdenProducto).options(
            selectinload(OrdenProducto.producto).selectinload(Producto.grupo),
            selectinload(OrdenProducto.orden)
        ).where(OrdenProducto.orden_id.in_(ids))
        return db.session.execute(stmt).scalars().all()