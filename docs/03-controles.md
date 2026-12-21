# 03. Controles de seguridad

- **Autenticación:** Argon2id con parámetros de memoria/coste explícitos, respuesta genérica, limitación por IP y sin `remember me`.
- **Sesiones:** Flask-Session server-side, identificador regenerado al login mediante `session.clear()`, logout limpia sesión, expiración por inactividad; cookies HttpOnly, Secure configurable y SameSite=Lax.
- **Autorización:** RBAC en servidor. Admin global; operador limitado a `owner_id`. Las rutas sensibles verifican permisos y propiedad.
- **CSRF:** Flask-WTF protege métodos inseguros; formularios incluyen token.
- **Validación:** longitudes, tipos, enteros, importes, SKU y rangos validados en servidor.
- **SQL:** SQLAlchemy ORM y expresiones parametrizadas. No concatenar entrada a SQL.
- **XSS:** autoescape Jinja; CSP sin scripts inline.
- **Errores:** respuestas genéricas y logging interno; debug deshabilitado en producción.
- **Secretos:** variables de entorno, `.env` ignorado, Gitleaks; vault recomendado en producción.
- **Transacciones:** actualización de existencias y registro de venta/compra se confirman juntos.
- **Contenedor:** usuario sin root, imagen slim, healthcheck y dependencias declaradas.
- **Operación:** backups cifrados, monitoreo, rotación de secretos, mínimo privilegio y parcheo continuo.

## Pendientes antes de producción
Implementar auditoría persistente append-only, MFA, política formal de contraseñas/recuperación, protección WAF, migraciones Alembic, pruebas de concurrencia, política de retención, gestión de claves, escaneo DAST y revisión de penetración. El prototipo no debe manejar datos reales hasta cerrar estas tareas.
