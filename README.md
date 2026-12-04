# GameTrade · Bazaar Gamer

Marketplace web de videojuegos hecho con Flask, SQLAlchemy y SQLite. Los usuarios compran, venden, ofertan y chatean; los **distribuidores** se registran con el código de una red de distribución y ven las ventas de su red; el **administrador** modera y gestiona las redes.

## Requisitos

- Python 3.11 o superior (probado con 3.13)
- No necesita internet para funcionar: Bootstrap, iconos, Chart.js y fuentes están en `app/static/vendor/`.

## Puesta en marcha

**Windows (PowerShell)**

```powershell
cd gametrade
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed.py
python run.py
```

**Linux / macOS**

```bash
cd gametrade
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python seed.py
python run.py
```

Abre <http://127.0.0.1:5000>.

`python seed.py` **borra y vuelve a crear** la base `instance/gametrade.db` con datos de ejemplo. La primera vez que arranca, la app genera una `SECRET_KEY` aleatoria en `instance/secret_key` (no la compartas ni la subas a un repositorio).

## Cuentas de demostración

Solo para pruebas locales; no las uses en un servidor real.

| Rol | Correo | Contraseña | Notas |
|---|---|---|---|
| Administrador | admin@bazaargamer.com | Admin1234 | Gestiona usuarios, publicaciones, reseñas y redes |
| Vendedor | seller@bazaargamer.com | Seller1234 | Usuario `jugador_pro` |
| Comprador | buyer@bazaargamer.com | Buyer12345 | Usuario `newplayer` |
| Distribuidor | distri.puno@bazaargamer.com | Distri1234 | Red Andina Sur |
| Distribuidor | distri.lima@bazaargamer.com | Distri1234 | Red Pacífico Norte |

**Códigos de red de demostración** (para probar «Soy distribuidor» en el registro):

| Red | Código | Límite | Expira |
|---|---|---|---|
| Red Andina Sur | `RD-ANDS-2026` | 5 distribuidores (2 usados) | 31/12/2027 |
| Red Pacífico Norte | `RD-PACN-4821` | 3 distribuidores (1 usado) | Sin fecha |

En la base solo se guarda el hash del código. Los códigos de las redes que crees desde **Administración → Redes de distribución** se generan al azar y se muestran **una sola vez**; si se pierde, usa «Regenerar código».

## Pruebas

```bash
python -m pytest            # 54 pruebas
python -m pytest --cov=app  # con cobertura
```

## Actualizar una base existente

Si ya tenías una base creada con la versión anterior y no quieres perder sus datos:

```bash
python migrate.py                 # migra instance/gametrade.db
python migrate.py ruta/a/otra.db  # o una base concreta, p. ej. la antigua gametrade.db
```

El script es idempotente: agrega la columna `user.red_id`, las tablas de redes y el rol `distribuidor` si faltan. La app aplica la misma actualización al arrancar.

## Variables de entorno opcionales

| Variable | Uso | Valor por defecto |
|---|---|---|
| `FLASK_CONFIG` | `development`, `testing` o `production` | `development` |
| `SECRET_KEY` | Clave de sesión. **Obligatoria en producción** | Aleatoria en `instance/secret_key` |
| `DATABASE_URL` | Otra base de datos SQLAlchemy | `sqlite:///instance/gametrade.db` |
| `RED_CODE_MAX_ATTEMPTS` | Intentos fallidos de código antes de bloquear | `5` |
| `RED_CODE_WINDOW_MINUTES` | Ventana del bloqueo | `15` |
| `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USE_TLS`, `MAIL_USERNAME`, `MAIL_PASSWORD` | Correo de recuperación de contraseña | En desarrollo no se envía |

## Estructura

```
gametrade/
├── app/
│   ├── blueprints/      auth, catalog, cart, orders, seller, chat, admin, distribuidor
│   ├── services/        lógica de negocio (incluye distribution_service.py)
│   ├── models/          modelos SQLAlchemy (incluye distribution.py)
│   ├── forms/           formularios Flask-WTF
│   ├── templates/       Jinja2 (partials/_brand_logo.html, distribuidor/, admin/redes…)
│   ├── static/          css, js, img (marca e ilustraciones), vendor (librerías locales)
│   └── migrations.py    actualización de esquema idempotente
├── tests/               pytest (test_distribucion.py es nuevo)
├── config.py · run.py · seed.py · migrate.py · requirements.txt
```

Más detalle en `../docs/` y en `Documentacion_GameTrade.docx`.
