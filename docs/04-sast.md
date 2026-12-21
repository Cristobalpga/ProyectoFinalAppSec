# 04. SAST y cadena de suministro

CI ejecuta Pytest, Bandit, Gitleaks, pip-audit, Trivy y generación SBOM SPDX. La publicación GHCR depende de que finalicen correctamente los jobs de pruebas y análisis. Se recomienda fijar todas las GitHub Actions por SHA completo revisado y dejar la etiqueta de versión como comentario; las etiquetas del ejemplo son mantenibles, pero no inmutables.

## Evidencias a conservar
- URL y SHA de ejecución de GitHub Actions.
- Salida de Pytest y Bandit.
- Resultado de Gitleaks (sin volcar secretos en artefactos).
- Reporte pip-audit con fecha y advisories.
- Reporte Trivy de imagen y digest.
- `sbom.spdx.json` y digest de imagen publicada.
- Aprobación de Quality Gate Sonar cuando se configure `SONAR_TOKEN`.

## Sonar
`sonar-project.properties` define fuentes y pruebas. Para incorporar SonarCloud/SonarQube al pipeline, configurar el servidor y token como secreto; nunca incluir token en YAML ni repositorio. El pipeline base ejecuta Bandit como SAST obligatorio.
