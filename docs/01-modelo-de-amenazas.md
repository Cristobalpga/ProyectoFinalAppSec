# 01. Modelo de amenazas

## Alcance, supuestos y limitaciones
Aplicación web interna de inventario, compras, ventas y facturas demostrativas. Hay un administrador y operadores. Se asume que el navegador y la red pueden ser hostiles; el servidor, runtime y base de datos están bajo control operativo. Solo se usan identidades y datos ficticios. No se cubren pagos, facturación fiscal, integraciones externas ni disponibilidad multi-región. El modelo debe actualizarse ante cambios de arquitectura.

## Activos y criticidad
| Activo | Criticidad | Justificación |
|---|---|---|
| Hashes de contraseña y cuentas | Alta | Compromiso permite suplantación y acceso al negocio. |
| Secretos de Flask y sesiones | Alta | Permiten falsificar/descifrar estado o comprometer sesiones. |
| BD de productos, stock, compras, ventas y facturas | Alta | Manipulación afecta integridad y confidencialidad comercial. |
| Registros de auditoría y logs | Media | Apoyan investigación; pueden contener metadatos sensibles. |
| Código fuente e imagen Docker | Alta | Código comprometido altera controles y ejecución. |
| Configuración TLS/proxy/entorno | Alta | Una configuración débil expone sesiones y servicios. |
| SBOM y dependencias | Media | Necesarios para conocer exposición a CVE. |
| Navegador del usuario | Media | Punto de entrada no confiable y posible robo de sesión. |
| Documentación ficticia | Baja | No contiene datos reales; ayuda a operar y verificar. |
| Disponibilidad de la aplicación | Media | Interrupción afecta operaciones comerciales. |

## DFD y fronteras de confianza

```mermaid
flowchart LR
  U[Usuario / navegador] -->|HTTPS, formularios| P((TB1: frontera Internet / proxy))
  P -->|HTTP interno autenticado| W[Flask + Gunicorn]
  W --> A[Autenticación / Argon2id / RBAC]
  W -->|ORM, credenciales de servicio| D[(PostgreSQL / SQLite)]
  W --> S[(Almacén de sesiones / Redis)]
  W --> L[Logs operativos]
  C[GitHub Actions: CI] -->|imagen firmada / SBOM| R[GHCR]
  R -->|pull con credencial limitada| P
  O[Operador de plataforma] -->|SSH / consola protegida| P
```

**TB1:** límite entre navegador/red pública y proxy/app. TLS termina en proxy confiable; el proxy solo debe reenviar cabeceras de cliente cuando esté explícitamente configurado. **TB2:** límite entre proceso de aplicación y BD/sesiones; credenciales con mínimo privilegio y red privada. **TB3:** límite entre repositorio/CI/registro de imágenes y entorno productivo; publicar solo tras controles, usar digest/SHA y credenciales efímeras.

## Matriz STRIDE
Escala cualitativa: probabilidad e impacto bajo/medio/alto. Riesgo inherente estimado; priorizar alto.

| ID / STRIDE | Activo | Escenario de ataque | Impacto | Prob. | Mitigación concreta |
|---|---|---|---|---|---|
| S1 Spoofing | Cuenta | Atacante prueba contraseñas filtradas contra `/login`. | Alto | Alta | Argon2id, límite 5/min y 20/h, MFA en producción, contraseñas únicas y alertas. |
| S2 Spoofing | Sesión | Robo de cookie por XSS o red sin TLS. | Alto | Media | HTTPS, HttpOnly, Secure, SameSite, CSP, expiración y rotación. |
| T1 Tampering | Inventario | Operador envía cantidad negativa o excesiva para alterar stock. | Alto | Media | Validación de servidor, rangos, constraints SQL y transacciones. |
| T2 Tampering | Venta/factura | Cambia el ID de producto o el precio en la petición. | Alto | Media | Consultar producto dentro del ámbito autorizado, tomar precio desde catálogo en servidor y registrar operación atómica. |
| R1 Repudiation | Movimientos | Usuario niega haber registrado una venta. | Medio | Media | Implementar log estructurado con actor, acción, objeto, timestamp y correlation ID; exportación append-only externa (pendiente de cerrar antes de producción). |
| R2 Repudiation | Administración | Administrador niega alta/cambio de rol. | Alto | Baja | Auditoría de cambios de usuarios, revisión periódica y retención protegida (pendiente de completar). |
| I1 Information Disclosure | Datos comerciales | Operador cambia `/invoices/ID` para consultar factura ajena. | Alto | Media | Filtro owner_id en cada consulta y 404 para objeto ajeno. |
| I2 Information Disclosure | Secretos | `.env` o clave de sesión se publica en Git. | Alto | Media | `.gitignore`, Gitleaks, secretos en vault y rotación inmediata. |
| I3 Information Disclosure | Errores | Excepción muestra SQL, rutas o stack trace. | Medio | Media | Manejador genérico, logs internos restringidos y no debug en producción. |
| D1 Denial of Service | Login/app | Automatiza solicitudes de autenticación o formularios. | Medio | Alta | Rate limit por IP, proxy/WAF, límites de cuerpo, monitoreo y Redis distribuido. |
| D2 Denial of Service | BD | Peticiones masivas provocan consultas/locks y agotan conexiones. | Alto | Media | Pool/timeouts, límites de paginación, rate limit, índices y pruebas de carga. |
| E1 Elevation of Privilege | Roles | Operador llama directamente endpoint administrativo. | Alto | Media | Decorador RBAC en servidor y pruebas negativas por rol. |
| E2 Elevation of Privilege | Objetos | Operador manipula ID para editar o borrar objeto ajeno. | Alto | Media | `get_owned_or_404`, scope por propietario en todas las operaciones. |
| E3 Elevation of Privilege | Cuenta | Usuario altera campo `role` en formulario no autorizado. | Alto | Baja | Solo endpoint admin permite crear roles; nunca confiar en rol enviado por usuario. |

## Priorización
Atender primero S1, S2, I1, I2, E1 y E2. Validar periódicamente controles con pruebas, revisión de logs y análisis de dependencias. El modelo no reemplaza una evaluación de penetración independiente.
