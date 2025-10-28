from app import crear_app

# Llama a la función 'crear_app' para inicializar Flask, cargar la configuración 
# y crear las tablas de la base de datos si es necesario.
app = crear_app()

# Esta condición asegura que el código solo se ejecuta si el script se llama 
# directamente (python run.py), y no cuando se importa.
if __name__ == '__main__':
    # Inicia el servidor de desarrollo.
    # debug=True: Permite recargar automáticamente al guardar cambios.
    # port=5000: Define el puerto donde correrá el Backend.
    app.run(debug=True, port=5000)
