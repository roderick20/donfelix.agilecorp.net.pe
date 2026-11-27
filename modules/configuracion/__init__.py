from flask import Blueprint

bp = Blueprint('configuracion', __name__, template_folder='templates')

from .routes import configuracion_routes
