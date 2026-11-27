# decorators.py
from functools import wraps
from flask import current_app

def menu_nombre(nombre_menu):
    """
    Decorador que asigna un nombre legible al menú y registra la ruta en DB.
    """
    def decorator(f):
        # Guardamos el nombre en la función para usarlo después
        f._menu_nombre = nombre_menu

        @wraps(f)
        def wrapped(*args, **kwargs):
            return f(*args, **kwargs)
        return wrapped
    return decorator