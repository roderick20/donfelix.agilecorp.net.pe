
# app.py
from flask import Flask, render_template, session, request, redirect, url_for
from util.config import config
from modules.db.models import db
# from database import init_database
from modules.auth import  bp as main_bp
# from facturacion.routes.producto_grupo import producto_grupo_bp
from modules.facturacion import bp as facturacion_bp
from modules.task import bp as task_bp
from modules.tutorial import bp as tutorial_bp
from modules.ordenes import bp as ordenes_bp
from modules.configuracion import bp as configuracion_bp
# from routes.facturas import facturas_bp
# from routes.reportes import reportes_bp
import os

def create_app(config_name='development'):
    app = Flask(__name__)

    # Configuración
    app.config.from_object(config[config_name])

    # Inicializar SQLAlchemy con la app
    db.init_app(app)
    
    # Inicializar base de datos
    # init_database()
    
    # Registrar blueprints
    app.register_blueprint(main_bp, url_prefix='/')

    app.register_blueprint(facturacion_bp, url_prefix='/facturacion')
    app.register_blueprint(task_bp, url_prefix='/task')
    app.register_blueprint(tutorial_bp, url_prefix='/tutorial')
    app.register_blueprint(ordenes_bp, url_prefix='/ordenes')
    app.register_blueprint(configuracion_bp, url_prefix='/configuracion')

    @app.before_request
    def require_login():
        # Lista de rutas públicas (no requieren login)
        public_endpoints = {
            'auth.login',      # Asegúrate de que coincida con el nombre de tu endpoint de login
            # 'auth.register',   # Si tienes registro público
            'static','uploads',          # Archivos estáticos siempre deben estar accesibles
        }

        # Si el endpoint actual no está en la lista pública y no hay sesión activa
        if request.endpoint and request.endpoint not in public_endpoints:
            if 'user_id' not in session:  # o la clave que uses para verificar login
                return redirect(url_for('auth.login'))
            
    @app.context_processor
    def inject_session():
        username = session.get('username')
        return dict(username=username)
    
    @app.after_request
    def after_request(response):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, public, max-age=0"
        response.headers["Expires"] = "0"
        response.headers["Pragma"] = "no-cache"
        return response

    return app

app = create_app()

if __name__ == '__main__':
    
    app.run(debug=True, host='0.0.0.0', port=9018)
    #app.run(debug=False) 


