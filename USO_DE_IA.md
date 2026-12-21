# Uso de herramientas de inteligencia artificial

## Herramientas utilizadas
Se utilizó un asistente de IA generativa como apoyo durante la planificación, diseño y elaboración inicial de este repositorio.

## Finalidad
- Proponer una arquitectura modular con Python y Flask.
- Elaborar un primer modelo de amenazas STRIDE y controles asociados.
- Asistir en la generación de código, plantillas, documentación y pruebas.
- Revisar coherencia entre requisitos, rutas, permisos y pipeline DevSecOps.

## Partes generadas o asistidas
La IA asistió en el borrador de la estructura del proyecto, modelos SQLAlchemy, rutas, plantillas HTML, pruebas automatizadas, workflows y documentación. La salida debe considerarse código asistido, no una certificación de seguridad.

## Revisión humana requerida
El equipo debe revisar cada cambio, ejecutar las pruebas, inspeccionar resultados de SAST/SCA/container scanning, validar configuración de despliegue y comprobar permisos con cuentas separadas. Deben revisarse especialmente dependencias, configuración de sesiones, autorización por objeto y operaciones de inventario concurrentes.

## Riesgos identificados
- Código inseguro o incorrecto generado por IA.
- Dependencias desactualizadas o vulnerables.
- Controles incompletos pese a pruebas verdes.
- Suposiciones incorrectas sobre procesos comerciales, fiscales o de infraestructura.
- Exposición accidental de secretos al proporcionar contexto a herramientas externas.

## Protección de datos y secretos
Solo se utilizaron datos ficticios. No se proporcionaron credenciales reales, datos personales de clientes ni información confidencial de una organización. Los secretos se configuran mediante variables de entorno y `.env` está excluido de Git. En un uso real, no se deben pegar secretos, logs sensibles ni datos personales en herramientas de IA sin autorización y controles contractuales.

## Limitaciones y responsabilidades
La IA no sustituye el criterio del arquitecto, desarrollador, responsable de seguridad, QA ni operaciones. El propietario del sistema es responsable de validar licencias, privacidad, cumplimiento normativo, pruebas, revisión de código, gestión de vulnerabilidades y autorización de producción. No se afirma que el sistema esté libre de vulnerabilidades.
