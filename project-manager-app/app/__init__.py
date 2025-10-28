from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from .config import Configuracion # Usamos la clase de configuración en español

# db: Instancia de SQLAlchemy, manejador de la base de datos.
db = SQLAlchemy()

def crear_app(config_class=Configuracion):
    # 1. Crea la instancia principal de la aplicación Flask
    app = Flask(__name__)
    
    # 2. Carga la configuración desde el archivo config.py
    app.config.from_object(config_class) 

    # Permitir tanto /ruta como /ruta/ sin redirigir (evita 308)
    app.url_map.strict_slashes = False

    # 3. Vincula la instancia de base de datos con la aplicación
    db.init_app(app) 

    # 4. Importa el Blueprint (agrupador de rutas) que contiene todo nuestro CRUD
    from app.routes.rutas_proyecto import blueprint_proyectos 
    
    # 5. Registra el Blueprint. Todas las rutas empezarán con /api/v1/projects
    app.register_blueprint(blueprint_proyectos, url_prefix='/api/v1/projects') 

    # 6. Crea las tablas de la base de datos si no existen, dentro del contexto de la aplicación
    with app.app_context():
        from app.models.proyecto import Proyecto # Importa el modelo en español
        db.create_all() # Ejecuta la creación de tablas

    # Añadir ruta raíz simple para evitar 404 en GET /
    @app.route('/')
    def index():
        return {'status': 'ok', 'message': 'API running'}, 200

    # Registrar blueprint de hitos/avances/colaboradores (archivo nuevo)
    from app.routes.api_milestones import bp_milestones
    app.register_blueprint(bp_milestones, url_prefix='/api/v1')

    CORS(app)  # permitir CORS en desarrollo

    return app
