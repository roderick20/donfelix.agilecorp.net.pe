from util.models import  db, Orden, OrdenProducto, OrdenServicio
from flask import Flask

from sqlalchemy.exc import SQLAlchemyError

app = Flask(__name__)
app.config.from_object('util.config.Config') 
db.init_app(app)
with app.app_context():
    orden = db.session.get(Orden, 3385)
    print(orden.id, orden.ticket, orden.estado, orden.transportista.razon_social, orden.transportista.razon_social, orden.transportista.direcciones[0].direccion)

    print(orden.transportista.direcciones.count())

    todas = db.session.execute(db.select(Orden)).scalars().all()
    print(f"Total órdenes: {len(todas)}")

    for o in todas[:3]:  # primeras 3
        print(o.id, o.ticket)