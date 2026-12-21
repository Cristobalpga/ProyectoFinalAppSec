# Informe técnico — Gestión Comercial Segura

## Resumen
Se define e implementa un prototipo web monolítico en Flask para inventario, compras, ventas y facturas demostrativas. Incluye dos roles, autenticación Argon2id, sesiones server-side, CSRF, rate limiting, ORM y aislamiento de objetos por propietario.

## Alcance
Administración de productos y existencias, registro de compras, ventas, generación de factura demostrativa, listado de usuarios para administradores y consultas limitadas por rol. Todos los datos de demostración son ficticios.

## Diseño
Flask + SQLAlchemy + SQLite/PostgreSQL + HTML/Jinja. La aplicación se ejecuta con Gunicorn dentro de Docker como usuario sin privilegios. La CI incorpora pruebas, Bandit, Gitleaks, pip-audit, Trivy y SBOM.

## Resultados esperados de QA
Las pruebas cubren autenticación, cierre de sesión, hash Argon2id, RBAC, IDOR, validación, transacciones, SQLi por ORM, CSRF y cabeceras. Los resultados deben obtenerse ejecutando `pytest -q`; no se presentan resultados simulados como evidencia.

## Riesgos residuales
No hay MFA, auditoría append-only completa, recuperación de contraseña, DAST, pruebas de carga ni certificación fiscal. Rate limit en memoria requiere Redis para varias réplicas. Las migraciones deben evolucionar a Alembic antes de producción.

## Conclusión
El repositorio proporciona una base funcional y verificable para desarrollo y staging. La puesta en producción queda condicionada a la revisión humana, ejecución de escaneos, hardening de infraestructura, restauración probada y cierre de pendientes de seguridad.
