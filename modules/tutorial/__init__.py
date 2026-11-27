from flask import Blueprint

bp = Blueprint('tutorial', __name__, template_folder='templates')

from .routes import tutorial_routes