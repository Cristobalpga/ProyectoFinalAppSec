# 02. Análisis de vulnerabilidades

| Superficie | Riesgo | Control/prueba | Estado esperado |
|---|---|---|---|
| Login | Fuerza bruta y enumeración | Rate limit y mensaje genérico | Verificar en entorno de despliegue |
| Sesiones | Robo/reutilización | Cookie segura, server-side, clear al logout | Ver tests y revisar proxy TLS |
| Autorización | IDOR y escalamiento | owner_id + RBAC | Tests de acceso cruzado |
| Formularios | CSRF | Flask-WTF global | POST sin token devuelve 400 |
| Datos | SQLi | SQLAlchemy ORM | Payload se trata como dato |
| Entradas | XSS/valores fuera de rango | Jinja autoescape y validación | Tests de validación |
| Errores | Filtración interna | Manejadores genéricos | Revisar logs y respuestas |
| Dependencias | CVE | pip-audit / Dependabot | Ejecutar en CI antes de publicar |
| Imagen | CVE/mala configuración | Trivy, usuario no root | Bloquear CRITICAL/HIGH conocidas |
| Secretos | Exposición | Gitleaks y variables de entorno | Bloquear secretos detectados |

## Procedimiento de verificación
1. Instalar dependencias desde un entorno limpio.
2. Ejecutar `pytest -q` y guardar salida como evidencia.
3. Ejecutar `bandit -r app scripts -ll`.
4. Ejecutar `pip-audit -r requirements.txt` y registrar fecha, versión y advisories.
5. Construir imagen y ejecutar `trivy image --severity HIGH,CRITICAL --exit-code 1 <imagen>`.
6. Ejecutar Gitleaks sobre el historial completo.
7. Corregir hallazgos, repetir y conservar reportes.

No se adjuntan resultados inventados. La evidencia válida es la salida real del pipeline y los artefactos de cada ejecución.
