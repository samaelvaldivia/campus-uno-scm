# Campus UNO — SCM Ops Blueprint
MVP académico: FastAPI, frontend HTML/JS, PostgreSQL, migraciones SQL, Docker y Kubernetes (K3s). Solo identificadores sintéticos; no introducir datos de personas. La entrega incluye una campaña de diez cambios preparados para PR, no PR aprobados. Las versiones de esta campaña se publican en un repositorio nuevo; el historial original se conserva fuera del repositorio en el ZIP de entrega.

- `python -m ops.gates`: gates locales con dependencias de requirements.txt.
- `DB_PASSWORD=... docker compose up --build`: desarrollo (contraseña hex generada, nunca registrada en Git).
- `release-cloud`: build único, GHCR, stage, promoción opcional a prod protegida.
- `rollback-cloud`: ejercicio de recuperación con feature flag.
- `docs/`: contratos, ADR, catálogo, runbook y plan de revisión.

La guía PDF contiene instrucciones completas. No ejecutar en un sistema con datos reales.
