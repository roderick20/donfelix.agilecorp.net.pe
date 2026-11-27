from sqlalchemy import select, or_
from modules.db.models import db, Ubigeo


class UbigeoRepository:

    @staticmethod
    def search(q):
        """Buscar ubigeo por departamento, provincia o distrito"""
        stmt = select(Ubigeo).where(
            or_(
                Ubigeo.dpto.ilike(f"%{q}%"),
                Ubigeo.prov.ilike(f"%{q}%"),
                Ubigeo.distrito.ilike(f"%{q}%")
            )
        ).order_by(Ubigeo.dpto, Ubigeo.prov, Ubigeo.distrito).limit(20)

        return db.session.execute(stmt).scalars().all()

    @staticmethod
    def get_by_code(ubigeo_code):
        """Obtener ubigeo por código"""
        stmt = select(Ubigeo).where(Ubigeo.ubigeo1 == ubigeo_code)
        return db.session.execute(stmt).scalar()
