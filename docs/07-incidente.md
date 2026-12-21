# 07. Procedimiento de incidente

## Activación
Cualquier indicio de cuenta comprometida, fuga de secreto, manipulación de inventario, acceso cruzado o indisponibilidad debe registrarse como incidente y notificarse al responsable de seguridad/operaciones.

## Pasos
1. **Detectar y registrar:** hora UTC, alerta, sistema afectado, actor/cuenta y alcance inicial. No copiar contraseñas, tokens ni cookies al ticket.
2. **Contener:** deshabilitar cuenta comprometida, revocar sesiones, bloquear credencial, aislar instancia o restringir red según impacto.
3. **Preservar evidencia:** exportar logs con integridad/hash, snapshot controlado y cadena de custodia; no alterar originales.
4. **Analizar:** revisar autenticaciones, cambios de roles, consultas, operaciones comerciales, CI/CD, imágenes y dependencias.
5. **Erradicar:** parchear, rotar secretos, reconstruir desde imagen confiable y eliminar persistencia.
6. **Recuperar:** restaurar backup validado, verificar integridad y reabrir servicio gradualmente.
7. **Comunicar:** informar a dirección, usuarios y autoridades cuando aplique la legislación y política de notificación.
8. **Lecciones aprendidas:** causa raíz, controles fallidos, acciones, responsable y fecha objetivo.

## Datos de contacto
Completar antes de producción: responsable de incidente, suplente, proveedor cloud, responsable de privacidad/legal y canal de escalamiento. Este documento no contiene contactos reales.
