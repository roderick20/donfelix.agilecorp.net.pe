from flask import Blueprint

bp = Blueprint('facturacion', __name__, template_folder='templates')

from .routes import (
    personeria_routes,
    producto_grupo, 
    producto_imagen, 
    producto_precio_routes,
    producto_routes, 
    producto_unidad, 
    tabla_general, 
    operacion, 
    tipo_cambio, 
    serie_correlativo, 
    operacion_reportes,
    operacion_reportes, 
    operacion_pdf, 
    personeria_search,
    operacion_configuracion_routes,
    sunat_consulta_routes,
    sunat_factura_routes,
    sunat_nota_credito_routes,
    nota_credito_routes,
    producto_precio_routes,
    producto_precio_detalle_routes)