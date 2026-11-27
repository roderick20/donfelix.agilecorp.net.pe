from flask import session
#from util.database import db, row_to_dict
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import select
from modules.db.models import OrdenServicio, OrdenServicio, db, Ticket


class TicketModel:

    #estado => 1 borrador, 2 enviado, 3 activo, 4 cerrado

    @staticmethod
    def get_all():
        stmt = select(Ticket)
        return list(db.session.execute(stmt).scalars()) 
    
    @staticmethod
    def get_ticket(ticket):
        stmt = (select(Ticket).where(Ticket.NroSalida == ticket))
        return db.session.execute(stmt).scalar()

        # query = ''' SELECT  
        #         `IdSalida`,  
        #         `NroSalida`,  
        #         `Horas`,  
        #         `Fechas`,  
        #         `Fechai`,  
        #         `Horai`,  
        #         `Pesoi`,  
        #         `Pesos`,  
        #         `Bruto`,  
        #         `Tara`,  
        #         `Neto`, 
        #         `Placa`, 
        #         `Observacion`,  
        #         `Producto`,  
        #         `Conductor`,  
        #         `Transportista`,  
        #         `RazonSocial`,  
        #         `Operadori`,   
        #         `Destarado`, 
        #         `Operadors`,  
        #         `carreta`,  
        #         `guia`,  
        #         `obs1`,  
        #         `obs2`,   
        #         `TransportistaId` 
        #             FROM `ticket` 
        #             WHERE NroSalida = %s'''
        # result =  db.query(query,(ticket,))

        # return result