from ast import stmt
from flask import session
from util.database import  row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select, or_, func
from modules.db.models import db,Personeria
from flask import jsonify



class PersoneriaRepository:
        
    @staticmethod
    def get_all():
        stmt =  select(Personeria)
        return db.session.execute(stmt).scalars().all() 
    
    @staticmethod
    def get_by_uniqueid(uniqueid):
        stmt = select(Personeria).where(Personeria.uniqueid == uniqueid)           
        return db.session.execute(stmt).scalar() 

    @staticmethod
    def search(q):
        stmt =  select(Personeria).where(
            or_(
                Personeria.razon_social.ilike(f"%{q}%"),
                Personeria.numero_doc.ilike(f"%{q}%")  # si tienes un campo 'codigo'
            )
        ).order_by(Personeria.razon_social).limit(10)

        return db.session.execute(stmt).scalars().all() 
    
    @staticmethod
    def create(form_data):
        try :

            nuevo_item = Personeria(
                razon_social=form_data.get('razon_social', '').strip(),
                nombre_comercial=form_data.get('nombre_comercial', '').strip(),
                tipo_doc=form_data.get('tipo_doc', '').strip(),
                numero_doc=form_data.get('numero_doc', '').strip(),
                contacto=form_data.get('contacto', '').strip(),
                telefono=form_data.get('telefono', '').strip(),
                email=form_data.get('email', '').strip(),
                creado_por=1                
            )
            db.session.add(nuevo_item)
            db.session.commit()          

            return { "success": True, "data": nuevo_item.id }

        except Exception as error:
            print(error)
            return { "success": False, "error": str(error) }