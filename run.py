import os
from app import create_app

config_name = os.environ.get("FLASK_CONFIG", "development")
app = create_app(config_name)

if __name__ == "__main__":
    # El modo debug depende de la configuración (nunca activo en producción)
    app.run(debug=app.config.get("DEBUG", False))
