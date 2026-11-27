from ast import stmt
from flask import session
from util.database import  row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select, or_, func
from modules.db.models import db, PersoneriaFile




class PersoneriaFileRepository:
        
    @staticmethod
    def get_all_by_personeria_id(personeria_id):
        stmt =  select(PersoneriaFile).where(PersoneriaFile.personeria_id == personeria_id)   
        return db.session.execute(stmt).scalars().all() 
    
