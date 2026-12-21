# Gestión Comercial Segura

Aplicación web Flask para administrar productos, existencias, compras, ventas y facturas con roles `admin` y `operador`, aislamiento de registros por propietario y controles de seguridad web.

## Requisitos
- Python 3.12 o superior.
- Docker/Compose opcional.
- SQLite para desarrollo; PostgreSQL recomendado para producción.

## Instalación local

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # PowerShell: Copy-Item .env.example .env
```

Edite `.env` y configure un `SECRET_KEY` aleatorio, `SESSION_SECRET` y las contraseñas ficticias de demostración. No reutilice estos valores en producción.

```bash
python scripts/init_db.py --demo
flask --app app:create_app run --debug
```

Abra `http://127.0.0.1:5000`. El inicializador crea `admin-demo` y `operador-demo` usando `SEED_ADMIN_PASSWORD` y `SEED_OPERATOR_PASSWORD` del entorno. No hay credenciales predeterminadas en el código.

## Pruebas

```bash
pytest -q
bandit -r app scripts
pip-audit -r requirements.txt
```

Las pruebas usan una base SQLite temporal y contraseñas generadas para el entorno de test. `pip-audit` consulta el estado actual del índice de vulnerabilidades; su resultado depende del momento de ejecución.

## Docker

```bash
docker build -t gestion-comercial-segura .
# Inicializar una vez el volumen con las credenciales demo del .env
docker run --rm --env-file .env -e DATABASE_URL=sqlite:////data/comercial.db \
  -v comercial-data:/data --entrypoint python gestion-comercial-segura scripts/init_db.py --demo
# Ejecutar la aplicación
docker run --rm -p 8000:8000 --env-file .env \
  -e DATABASE_URL=sqlite:////data/comercial.db \
  -v comercial-data:/data gestion-comercial-segura
```

Para producción, use PostgreSQL administrado, Redis para sesiones, TLS en un proxy confiable y secretos desde un gestor dedicado. `compose.production.yml` espera un `.env` seguro en `/opt/gestion-comercial` y el workflow manual requiere secretos `PRODUCTION_HOST`, `PRODUCTION_USER`, `PRODUCTION_SSH_KEY`, `PRODUCTION_KNOWN_HOSTS`, `GHCR_USER` y `GHCR_PULL_TOKEN`. No exponga el servidor de desarrollo Flask.

## Roles y aislamiento
- `admin`: administración de usuarios, consulta global y operaciones comerciales globales.
- `operador`: gestiona sus propios productos, compras, ventas y facturas. Los objetos de otro operador no son accesibles por ID.

## Modelo de seguridad
- Argon2id para contraseñas.
- Sesiones del lado servidor, cookies HttpOnly/Secure/SameSite y expiración por inactividad.
- Rotación de sesión al autenticar e invalidación al cerrar sesión.
- CSRF en formularios POST.
- Rate limiting en login y límite adicional por IP.
- SQLAlchemy ORM, validación en servidor, errores genéricos y cabeceras defensivas.
- Secretos únicamente por variables de entorno.

## Limitaciones conocidas
- No es un sistema fiscal ni certifica facturas ante la DGI de Panamá.
- No integra pagos, correo, contabilidad ni facturación electrónica.
- No implementa multiempresa legal, conciliación bancaria ni impuestos configurables.
- El rate limiter en memoria es apropiado para desarrollo/instancia única; en producción distribuida configure Redis mediante `RATELIMIT_STORAGE_URI`.
- La base SQLite no se recomienda para concurrencia de producción.
- La aplicación necesita revisión independiente, pruebas de carga, hardening de infraestructura y evaluación de cumplimiento antes de manejar información real.
