from ast import stmt
from flask import session
from util.database import row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select, func
from modules.db.models import db,  OrdenProducto
from flask import jsonify


class OrdenProductoRepository:

    @staticmethod
    def get_by_orden_id(orden_id):
        stmt = ( select(OrdenProducto)           
            .options(
                selectinload(OrdenProducto.producto)
            )).where(OrdenProducto.orden_id == orden_id)
        return db.session.execute(stmt).scalars().all() 