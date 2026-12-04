"""Exporta GameTrade / Bazaar Gamer como un SITIO HTML ESTÁTICO (carpeta docs/).

Sirve para publicarlo gratis en GitHub Pages: cualquiera con el enlace puede
recorrer el sistema (inicio, catálogo, detalle de juegos, y las vistas de cada
rol) sin instalar nada. Es una DEMOSTRACIÓN de solo lectura: los formularios
(comprar, ofertar, iniciar sesión...) necesitan el servidor Flask, así que en
la versión web muestran un aviso.

Uso (desde la carpeta gametrade, con el entorno virtual activado):

    python exportar_html.py

Resultado: carpeta  docs/  lista para subir a GitHub.
No modifica tu base de datos: trabaja sobre una copia temporal.
"""
import os
import re
import shutil
import sys
import tempfile
import posixpath
from collections import deque
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "docs"
GITHUB_URL = "https://github.com/Heroalexander8/gametrade"
MAX_PAGINAS_POR_ROL = 150

# Vistas: nombre, carpeta de salida, usuario demo, contraseña demo, página de inicio
ROLES = [
    ("Público", "", None, None, "/"),
    ("Comprador", "comprador", "buyer@bazaargamer.com", "Buyer12345", "/"),
    ("Vendedor", "vendedor", "seller@bazaargamer.com", "Seller1234", "/seller/dashboard"),
    ("Distribuidor", "distribuidor", "distri.puno@bazaargamer.com", "Distri1234", "/distribuidor/dashboard"),
    ("Administrador", "admin", "admin@bazaargamer.com", "Admin1234", "/admin/users"),
]

# Rutas que NO se exportan (acciones o páginas que no tienen sentido en estático)
EXCLUIR = re.compile(r"^/(api/|static/|auth/logout|auth/reset-password|cart/checkout)")


def preparar_app():
    """Crea la app apuntando a una COPIA de la base de datos."""
    db_real = BASE / "instance" / "gametrade.db"
    if not db_real.exists():
        sys.exit("No encuentro instance/gametrade.db. Ejecuta primero:  python seed.py")
    tmp = Path(tempfile.mkdtemp(prefix="gt_export_")) / "gametrade.db"
    shutil.copy2(db_real, tmp)
    os.environ["DATABASE_URL"] = "sqlite:///" + tmp.as_posix()
    sys.path.insert(0, str(BASE))
    from app import create_app
    app = create_app("development")
    app.config["WTF_CSRF_ENABLED"] = False
    app.config["TESTING"] = True
    return app


def archivo_de(ruta: str, carpeta_rol: str) -> str:
    """'/catalog/3' -> 'catalog/3.html'  (relativo a docs/)."""
    r = ruta.strip("/")
    nombre = "index.html" if not r else r + ".html"
    return posixpath.join(carpeta_rol, nombre) if carpeta_rol else nombre


def limpiar(href: str):
    """Quita query y ancla; devuelve la ruta interna o None si no es interna."""
    if not href.startswith("/") or href.startswith("//"):
        return None
    return re.split(r"[?#]", href, maxsplit=1)[0] or "/"


ATRIBUTO = re.compile(r'(href|src|action)="(/[^"]*)"')
ENLACES = re.compile(r'href="(/[^"#?]*)(?:[?#][^"]*)?"')


def rastrear(client, carpeta_rol, inicio):
    """Recorre las páginas alcanzables desde 'inicio' y devuelve {ruta: html}."""
    paginas, alias = {}, {}
    cola, vistos = deque([inicio, "/"]), set()
    while cola and len(paginas) < MAX_PAGINAS_POR_ROL:
        ruta = cola.popleft()
        if ruta in vistos or EXCLUIR.match(ruta):
            continue
        vistos.add(ruta)
        resp = client.get(ruta, follow_redirects=False)
        saltos = 0
        while resp.status_code in (301, 302, 303, 307, 308) and saltos < 5:
            destino = limpiar(resp.headers.get("Location", "")) or limpiar("/" + resp.headers.get("Location", "").split("://", 1)[-1].split("/", 1)[-1])
            if not destino:
                break
            alias[ruta] = destino
            ruta_real = destino
            if EXCLUIR.match(ruta_real):
                break
            resp = client.get(ruta_real, follow_redirects=False)
            saltos += 1
            ruta = ruta_real
            vistos.add(ruta)
        if resp.status_code != 200 or "text/html" not in resp.content_type:
            continue
        html = resp.get_data(as_text=True)
        paginas[ruta] = html
        for m in ENLACES.finditer(html):
            destino = m.group(1)
            if destino not in vistos and not EXCLUIR.match(destino):
                cola.append(destino)
    return paginas, alias


def barra_demo(rol_actual, rutas_inicio, ruta_pagina, carpeta_rol):
    """Cinta superior para cambiar de vista y aviso de demostración."""
    desde = posixpath.dirname(archivo_de(ruta_pagina, carpeta_rol)) or "."
    items = []
    for nombre, destino in rutas_inicio:
        rel = posixpath.relpath(destino, desde)
        activo = " style=\"background:#7c3aed;color:#fff\"" if nombre == rol_actual else ""
        items.append(f'<a href="{rel}"{activo}>{nombre}</a>')
    return (
        '<div id="demo-bar" style="background:#1e1b2e;color:#e9e3ff;font:13px/1.4 system-ui,sans-serif;'
        'padding:8px 14px;display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;justify-content:center;'
        'border-bottom:1px solid #7c3aed">'
        '<strong>Demostración estática de GameTrade</strong>'
        '<span style="opacity:.8">Ver como:</span>' + "".join(items) +
        f'<a href="{GITHUB_URL}" target="_blank" rel="noopener">Código en GitHub</a>'
        "</div>"
        "<style>#demo-bar a{color:#e9e3ff;text-decoration:none;border:1px solid #7c3aed;"
        "border-radius:999px;padding:2px 10px}#demo-bar a:hover{background:#7c3aed}"
        "#demo-toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#1e1b2e;"
        "color:#fff;border:1px solid #f97316;border-radius:12px;padding:12px 18px;font:14px system-ui;"
        "z-index:99999;box-shadow:0 8px 30px #0008;display:none;max-width:90vw;text-align:center}</style>"
    )


SCRIPT_DEMO = """
<div id="demo-toast">Modo demostración: esta acción necesita el servidor Flask (descarga el código desde GitHub para probarla completa).</div>
<script>
(function(){
  var t=document.getElementById('demo-toast'), h;
  function aviso(){ t.style.display='block'; clearTimeout(h); h=setTimeout(function(){t.style.display='none'},3500); }
  document.addEventListener('submit', function(e){ e.preventDefault(); e.stopImmediatePropagation(); aviso(); }, true);
})();
</script>
"""

# Se inserta al inicio de <body>: evita errores de red de los scripts del sistema.
STUB_FETCH = (
    "<script>window.fetch=function(){return Promise.resolve(new Response("
    "JSON.stringify({count:0,items:[],ok:true}),{headers:{'Content-Type':'application/json'}}))};</script>"
)


def convertir(html, ruta_pagina, carpeta_rol, paginas, alias, rutas_inicio, rol_actual):
    """Reescribe enlaces a rutas relativas y añade la barra de demostración."""
    archivo = archivo_de(ruta_pagina, carpeta_rol)
    desde = posixpath.dirname(archivo) or "."
    inicio_publico = "index.html"

    def a_relativo(destino_archivo):
        return posixpath.relpath(destino_archivo, desde)

    def reemplazo(m):
        attr, valor = m.group(1), m.group(2)
        ruta = limpiar(valor)
        suf = ""
        if "#" in valor:
            suf = "#" + valor.split("#", 1)[1]
        if ruta.startswith("/static/"):
            return f'{attr}="{a_relativo(ruta.lstrip("/"))}"'
        if ruta == "/auth/logout":
            return f'{attr}="{a_relativo(inicio_publico)}"'
        if attr == "action":
            return 'action="#"'
        ruta = alias.get(ruta, ruta)
        if ruta in paginas:
            return f'{attr}="{a_relativo(archivo_de(ruta, carpeta_rol))}{suf}"'
        # Sin versión exportada: queda como enlace inerte
        return f'{attr}="#"' if attr == "href" else m.group(0)

    html = html.replace("/static/uploads/listings/placeholder.png", "/static/img/game-placeholder.svg")
    html = ATRIBUTO.sub(reemplazo, html)
    # url(/static/...) en estilos en línea
    html = re.sub(r"url\((['\"]?)/static/([^)'\"]+)\1\)",
                  lambda m: f"url({a_relativo('static/' + m.group(2))})", html)
    # Token CSRF y metadatos que no sirven en estático
    html = re.sub(r'<meta name="csrf-token"[^>]*>', "", html)
    html = re.sub(r'<input[^>]*name="csrf_token"[^>]*>', "", html)

    barra = barra_demo(rol_actual, rutas_inicio, ruta_pagina, carpeta_rol)
    html = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + STUB_FETCH + barra, html, count=1)
    html = html.replace("</body>", SCRIPT_DEMO + "</body>", 1)
    return archivo, html


def main():
    app = preparar_app()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    # Recursos estáticos compartidos
    shutil.copytree(BASE / "app" / "static", OUT / "static",
                    ignore=shutil.ignore_patterns(".gitkeep", "__pycache__"))
    (OUT / ".nojekyll").write_text("")

    # Primero rastreamos todas las vistas (hace falta saber qué páginas existen
    # para elegir bien los enlaces de la cinta de demostración).
    resultados = {}
    for nombre, carpeta, correo, clave, inicio in ROLES:
        client = app.test_client()
        if correo:
            r = client.post("/auth/login", data={"username_or_email": correo, "password": clave},
                            follow_redirects=False)
            r2 = client.get("/auth/profile")
            if r2.status_code != 200:
                print(f"  [omitido] {nombre}: no pude iniciar sesión con {correo} (¿cambiaste la contraseña?)")
                continue
        paginas, alias = rastrear(client, carpeta, inicio)
        if not paginas:
            print(f"  [omitido] {nombre}: sin páginas")
            continue
        resultados[nombre] = (carpeta, inicio, paginas, alias)
        print(f"  {nombre:<14} {len(paginas):>3} páginas")

    rutas_inicio = []
    for nombre, (carpeta, inicio, paginas, alias) in resultados.items():
        inicio_real = alias.get(inicio, inicio)
        rutas_inicio.append((nombre, archivo_de(inicio_real, carpeta)))

    total = 0
    for nombre, (carpeta, inicio, paginas, alias) in resultados.items():
        for ruta, html in paginas.items():
            archivo, nuevo = convertir(html, ruta, carpeta, paginas, alias, rutas_inicio, nombre)
            destino = OUT / archivo
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(nuevo, encoding="utf-8")
            total += 1
        # Las rutas con redirección también necesitan archivo (p. ej. /auth/login logueado)
        for origen, destino_ruta in alias.items():
            if origen in paginas or destino_ruta not in paginas:
                continue
            archivo, nuevo = convertir(paginas[destino_ruta], destino_ruta, carpeta, paginas, alias, rutas_inicio, nombre)
            f = OUT / archivo_de(origen, carpeta)
            f.parent.mkdir(parents=True, exist_ok=True)
            # El alias comparte contenido; se reescribe con rutas relativas a su propia carpeta
            _, nuevo2 = convertir(paginas[destino_ruta], origen, carpeta, paginas, alias, rutas_inicio, nombre)
            f.write_text(nuevo2, encoding="utf-8")

    print(f"\nListo: {total} páginas en {OUT}")
    print("Abre docs/index.html para ver el resultado, o súbelo a GitHub y activa Pages (carpeta /docs).")


if __name__ == "__main__":
    main()
