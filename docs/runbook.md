# Runbook de nube
1. CI verde en SHA exacto, ticket y PR revisado; release desde main. GitHub Actions publica ambas imágenes en GHCR una sola vez y registra digests.
2. K3s: namespaces campus-stage y campus-prod; secret campus-db por entorno, PVC independiente, Job de migración antes del rollout. `release-cloud` usa `ops/remote.sh`, que verifica la clave SSH conocida.
3. Stage: comprobar health, versión, logs, digest real y PVC. Prod: aprobar environment y promover los mismos digests; rolling con maxUnavailable=0. No reconstruir.
4. Umbral: HTTP 5xx >5% durante 5 minutos o health no disponible; suspender promoción, preservar logs y DB; restaurar flag o digest anterior compatible. El ejercicio controlado `rollback-cloud` desactiva flag, comprueba 503, restaura y comprueba 200. No ejecutar con usuarios reales.
5. Si falla el rollout, inspeccionar `kubectl -n campus-prod get pods` y `rollout status`, restaurar imágenes anteriores mediante `kubectl set image` (ambas) y comprobar health. Respaldar DB antes de migraciones; nunca borrar PVC ni revertir DDL destructivo automáticamente.
6. Descargar logs/artifacts de los workflows; registrar incidente y DORA. Ver guía PDF para comandos y permisos.
