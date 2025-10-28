import os

# Obtiene la ruta absoluta del directorio base
directorio_base = os.path.abspath(os.path.dirname(__file__))

class Configuracion:
    # Usar variable de entorno SECRET_KEY para que sea estable entre reinicios;
    # en desarrollo se usa 'dev-secret' si no está presente.
    LLAVE_SECRETA = os.environ.get('SECRET_KEY', 'dev-secret')
    
    # SQLALCHEMY_DATABASE_URI: Define dónde se guardará la base de datos (SQLite en este caso).
    # 'sqlite:///' indica que es una base de datos SQLite.
    # Se une la ruta base con el nombre del archivo de la base de datos ('app.db').
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(directorio_base, 'app.db')
    
    # SQLALCHEMY_TRACK_MODIFICATIONS: Deshabilita una función de seguimiento obsoleta.
    # Esto es una buena práctica para evitar advertencias de rendimiento.
    SQLALCHEMY_TRACK_MODIFICATIONS = False
