from ast import stmt
from flask import session
from util.database import row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select, func
from flask import jsonify

from modules.db.models  import db, ProductoUnidad

class ProductoUnidadRepository:
        
    @staticmethod
    def get_all():
        stmt =  select(ProductoUnidad).order_by(ProductoUnidad.visible.asc())
        return db.session.execute(stmt).scalars().all() 

    @staticmethod
    def get_by_uniqueid(uniqueid):
        stmt = select(ProductoUnidad).where(ProductoUnidad.uniqueid == uniqueid)           
        return db.session.execute(stmt).scalar() 