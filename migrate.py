"""
Actualiza una base de datos existente al esquema actual (redes de distribución).

Uso:
    python migrate.py                 # usa la base configurada (instance/gametrade.db)
    python migrate.py ruta/a/otra.db  # migra una base concreta (p. ej. la antigua gametrade.db)

Es idempotente: puedes ejecutarlo varias veces sin efectos secundarios.
No borra datos. Si prefieres empezar de cero, usa `python seed.py`.
"""
import os
import sys
from pathlib import Path


def main():
    if len(sys.argv) > 1:
        db_path = Path(sys.argv[1]).resolve()
        if not db_path.exists():
            sys.exit(f"No existe el archivo {db_path}")
        os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"
    from app import create_app
    from app.migrations import upgrade_schema
    app = create_app(os.environ.get("FLASK_CONFIG", "development"))
    with app.app_context():
        acciones = app.config.get("SCHEMA_UPGRADES", []) + upgrade_schema()
        print("Base de datos:", app.config["SQLALCHEMY_DATABASE_URI"])
        print("Esquema al día." if not acciones else "\n".join(f"  ✔ {a}" for a in acciones))


if __name__ == "__main__":
    main()
