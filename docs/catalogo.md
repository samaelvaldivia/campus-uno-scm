# Catálogo de CI
|ID|Ruta|Responsable propuesto|
|---|---|---|
|CI-01|api/main.py|Backend|
|CI-02|web/index.html|Frontend|
|CI-03|db/001_initial.sql|DBA|
|CI-04|db/002_estado.sql|DBA|
|CI-05|compose.yaml|Ops|
|CI-06|requirements.txt|Backend|
|CI-07|tests/test_api.py|QA|
|CI-08|.github/workflows/ci.yml|SCM|
|CI-09|VERSION|Release|
|CI-10|docs/ADR-003.md|SCM|

|CI-11|api/Dockerfile|Ops|
|CI-12|web/Dockerfile|Ops|
|CI-13|web/default.conf|Ops|
|CI-14|ops/gates.py|QA|
|CI-15|ops/check.py|Seguridad|
|CI-16|docs/contrato.md|Ops|
|CI-17|tests/test_campus.py|QA|
|CI-18|.github/workflows/publish.yml|SCM|
|CI-19|ops/lint.py|QA|
|CI-20|compose.release.yaml|Ops|

Identidad de revisión: campaña cloud (histórico v1.0.1 separado); el estado es técnico, no aprobación. Cualquier cambio en requisitos, scripts, dependencias o contrato exige ticket, revisión y actualización de pruebas. Responsables son roles propuestos.

Extensión cloud: CI-21 ops/k8s/db.yaml (DBA); CI-22 ops/k8s/app.yaml (Ops); CI-23 ops/k8s/migrate.yaml (DBA); CI-24 ops/cloud.sh (Ops); CI-25 ops/remote.sh (SCM); CI-26 ops/bootstrap-vps.sh (Ops); CI-27 workflow rollback.yml (Ops). Roles propuestos, asignar personas reales.
