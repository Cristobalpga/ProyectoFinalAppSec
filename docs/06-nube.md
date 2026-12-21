# 06. Despliegue en nube / producción

## Topología
Internet → DNS → CDN/WAF opcional → reverse proxy Nginx/Traefik con TLS → Gunicorn/Flask en red privada → PostgreSQL administrado y Redis privado. El contenedor no debe publicar PostgreSQL/Redis a Internet.

## HTTPS
- Usar certificado válido (ACME/Let's Encrypt o CA corporativa) y TLS 1.2/1.3.
- Redirigir HTTP a HTTPS en proxy; HSTS después de validar HTTPS extremo a extremo.
- Configurar `SESSION_COOKIE_SECURE=true`.
- Confiar en `X-Forwarded-*` solo si el proxy está controlado y se configura ProxyFix con número exacto de proxies.

## Secretos y configuración
Generar `SECRET_KEY` y `SESSION_SECRET` criptográficamente aleatorios y diferentes. Guardarlos en Vault/Secrets Manager/secretos del orquestador. Rotar ante sospecha y limitar acceso por identidad de workload. `DATABASE_URL` debe usar TLS y un usuario de BD dedicado.

## Cookies y cabeceras
HttpOnly, Secure, SameSite=Lax; CSP, X-Content-Type-Options, X-Frame-Options, Referrer-Policy y Permissions-Policy. Revisar CSP con pruebas de navegador antes de ampliar recursos permitidos.

## Backups
- Backup PostgreSQL diario + WAL/PITR si el RPO lo exige.
- Cifrado en tránsito y reposo; cuenta de backup separada e inmutable.
- Retención propuesta: 30 días diarios y 12 mensuales, ajustable a política.
- Prueba trimestral de restauración y medición RPO/RTO.
- No guardar backups en el mismo volumen/credencial que producción.

## Logs y monitoreo
Centralizar logs de proxy, aplicación, PostgreSQL y plataforma. Alertar por fallos de login, 403/404 anómalos, 5xx, latencia, saturación, cambios de privilegios, fallos de backup y nuevas CVE. No registrar contraseñas, cookies, tokens ni datos personales. Definir retención y acceso por rol.

## Mínimo privilegio
- Contenedor como UID no root.
- Usuario PostgreSQL solo con permisos sobre el esquema requerido; sin superuser/CREATEDB.
- Redis privado con ACL y TLS.
- CI con `contents: read`; `packages: write` solo en job publish.
- Operadores sin permisos de despliegue; producción requiere environment protegido y aprobación.

## Actualización y reversión
1. Revisar PR, tests, SAST, SCA, secretos, Trivy y SBOM.
2. Publicar imagen inmutable identificada por SHA/digest.
3. Ejecutar backup y comprobar restauración reciente.
4. Desplegar en staging; ejecutar smoke tests y migraciones compatibles.
5. Aprobación de producción; despliegue gradual.
6. Si falla, volver al digest anterior. Restaurar BD solo si el cambio de esquema/datos lo exige y existe plan validado.
7. Registrar cambio, responsable, hora, resultado e incidentes.

El workflow `deploy.yml` realiza despliegue manual por SSH a `/opt/gestion-comercial` usando host key fijada, token GHCR por stdin e imagen identificada por SHA. Requiere los secretos documentados en README y un `.env` preconfigurado en el servidor. Validar el mecanismo en staging antes de habilitar el environment de producción.
