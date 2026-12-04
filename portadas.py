"""Revisa qué portadas de juegos existen en app/static/img/portadas/.

Uso (desde la carpeta gametrade):  python portadas.py
Lee los juegos de la base de datos y muestra cuáles ya tienen imagen y
cuáles faltan, con el nombre exacto de archivo que debes usar.
"""
import os
import sys

from app import create_app
from app.models.catalog import Game
from app.utils import _slug_archivo, COVER_EXTS, COVERS_SUBDIR


def main():
    app = create_app("development")
    with app.app_context():
        carpeta = os.path.join(app.static_folder, *COVERS_SUBDIR.split("/"))
        os.makedirs(carpeta, exist_ok=True)
        existentes = {f.lower() for f in os.listdir(carpeta)}
        juegos = Game.query.order_by(Game.title).all()
        if not juegos:
            print("No hay juegos en la base de datos. Ejecuta primero:  python seed.py")
            return 1

        faltan, usados = [], set()
        print(f"Carpeta: {carpeta}\n")
        for g in juegos:
            base = _slug_archivo(g.title)
            encontrado = next((base + e for e in COVER_EXTS if base + e in existentes), None)
            if encontrado:
                usados.add(encontrado)
                print(f"  OK       {encontrado:<34} {g.title}")
            else:
                faltan.append((base + ".jpg", g.title))
                print(f"  FALTA    {base + '.jpg':<34} {g.title}")

        sobran = sorted(f for f in existentes
                        if f.endswith(COVER_EXTS) and f not in usados)
        if sobran:
            print("\nArchivos que no coinciden con ningún juego (revisa el nombre):")
            for f in sobran:
                print("  ?", f)
        print(f"\nResumen: {len(usados)} con portada, {len(faltan)} faltan, {len(juegos)} juegos.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
