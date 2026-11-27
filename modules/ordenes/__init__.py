from flask import Blueprint

bp = Blueprint('ordenes', __name__, template_folder='templates')

from .routes import orden_routes,personeria_search,constancia_routes,certificado_routes,ticket_routes,ordentofactura_routes