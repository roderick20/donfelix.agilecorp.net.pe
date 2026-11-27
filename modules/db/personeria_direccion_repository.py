from ast import stmt
from flask import session
from util.database import  row_to_dict, sqlalchemy_obj_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select, or_, func
from modules.db.models import db, PersoneriaDireccion, Ubigeo
from flask import jsonify



class PersoneriaDireccionRepository:

    @staticmethod
    def get_all_by_personeria(personeria_id):
        stmt = select(PersoneriaDireccion).where(PersoneriaDireccion.personeria_id == personeria_id)
        return db.session.execute(stmt).scalars().all()

    @staticmethod
    def get_by_uniqueid(uniqueid):
        stmt = select(PersoneriaDireccion).where(PersoneriaDireccion.uniqueid == uniqueid)
        return db.session.execute(stmt).scalar()

    @staticmethod
    def create(form_data):
        try:
            # Obtener información del ubigeo
            ubigeo_code = form_data.get('ubigeo', '').strip()
            ubigeo_info = None
            if ubigeo_code:
                ubigeo_stmt = select(Ubigeo).where(Ubigeo.ubigeo1 == ubigeo_code)
                ubigeo_info = db.session.execute(ubigeo_stmt).scalar()

            nuevo_item = PersoneriaDireccion(
                direccion=form_data.get('direccion', '').strip(),
                ubigeo=ubigeo_code,
                departamento=ubigeo_info.dpto if ubigeo_info else '',
                provincia=ubigeo_info.prov if ubigeo_info else '',
                ciudad=ubigeo_info.distrito if ubigeo_info else '',
                personeria_id=form_data.get('personeria_id', ''),
                creado_por=1
            )
            db.session.add(nuevo_item)
            db.session.commit()

            return { "success": True, "data": nuevo_item.uniqueid }

        except Exception as error:
            print(error)
            db.session.rollback()
            return { "success": False, "error": str(error) }

    @staticmethod
    def delete(uniqueid):
        try:
            direccion = PersoneriaDireccionRepository.get_by_uniqueid(uniqueid)
            if direccion:
                db.session.delete(direccion)
                db.session.commit()
                return { "success": True }
            return { "success": False, "error": "Dirección no encontrada" }
        except Exception as error:
            print(error)
            db.session.rollback()
            return { "success": False, "error": str(error) }