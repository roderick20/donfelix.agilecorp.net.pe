from ast import stmt
from flask import session
from util.database import row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select, func
from modules.db.models import db, OperacionConfiguracion
from flask import jsonify


class OperacionConfiguracion:
    
    @staticmethod
    def get_by_orden_ids(ids: list):
        stmt = select(OperacionConfiguracion)
        return db.session.execute(stmt).scalars().all()