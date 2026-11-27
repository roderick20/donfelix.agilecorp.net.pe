from ast import stmt
from flask import session
from util.database import row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select, func
from flask import jsonify

from modules.db.models  import db, SerieCorrelativo

class SerieCorrelativoRepository:
        
    @staticmethod
    def get_all():
        stmt =  select(SerieCorrelativo)
        return db.session.execute(stmt).scalars().all() 