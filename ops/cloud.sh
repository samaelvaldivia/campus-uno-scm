#!/usr/bin/env bash
set -Eeuo pipefail
export KUBECONFIG="${KUBECONFIG:-$HOME/.kube/config}"
cd "$(dirname "$0")"
mode=${1:?deploy or rollback}; env=${2:?stage or prod}
[[ $env == stage || $env == prod ]]
ns=campus-$env
k() { kubectl -n "$ns" "$@"; }
waitroll() { k rollout status deployment/"$1" --timeout=240s; }
if [[ $mode == deploy ]]; then
  api=${3:?}; web=${4:?}; version=${5:?}; run=${6:?}
  [[ $api =~ ^ghcr\.io/[a-z0-9._/-]+@sha256:[a-f0-9]{64}$ ]]
  [[ $web =~ ^ghcr\.io/[a-z0-9._/-]+@sha256:[a-f0-9]{64}$ ]]
  [[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
  k get secret campus-db ghcr -o name
  k apply -f k8s/db.yaml
  k rollout status statefulset/db --timeout=240s
  k delete job campus-migrate --ignore-not-found --wait=true
  sed -e "s|__API__|$api|g" -e "s|__ENV__|$env|g" k8s/migrate.yaml | k apply -f -
  if ! k wait --for=condition=complete job/campus-migrate --timeout=180s; then k logs job/campus-migrate; exit 1; fi
  k logs job/campus-migrate
  k exec statefulset/db -- psql -U campus -d campus -c "SELECT version FROM schema_migrations ORDER BY version;"
  sed -e "s|__API__|$api|g" -e "s|__WEB__|$web|g" -e "s|__ENV__|$env|g" k8s/app.yaml | k apply -f -
  waitroll api; waitroll web
  test "$(k get deploy api -o jsonpath='{.spec.template.spec.containers[0].image}')" = "$api"
  test "$(k get deploy web -o jsonpath='{.spec.template.spec.containers[0].image}')" = "$web"
  k get pods -o custom-columns=NAME:.metadata.name,IMAGE:.spec.containers[0].image,IMAGE_ID:.status.containerStatuses[0].imageID
  k get pvc
  for component in api web; do
    k get pods -l app="$component" -o json | python3 -c 'import json,sys; expected=sys.argv[1]; pods=json.load(sys.stdin)["items"]; active=[p for p in pods if not p["metadata"].get("deletionTimestamp")]; assert len(active)==2; assert all(p["spec"]["containers"][0]["image"]==expected and p["status"]["containerStatuses"][0]["ready"] for p in active); print("Two ready replicas:", expected)' "$([[ $component == api ]] && echo "$api" || echo "$web")"
  done
  k exec deploy/web -- wget -qO- http://127.0.0.1/health | tee /tmp/campus-health-"$env".json
  python3 -c 'import json,sys; x=json.load(open(sys.argv[1])); assert x["status"]=="ok" and x["version"]==sys.argv[2] and x["env"]==sys.argv[3]' /tmp/campus-health-"$env".json "$version" "$env"
  if [[ $env == stage ]]; then
    # Synthetic rejection is repeatable and does not create records.
    k exec deploy/web -- wget -qO- --header='Content-Type: application/json' --post-data='{"estudiante":"SCM-STAGE-CHECK","aprobadas":[]}' http://127.0.0.1/inscripciones | python3 -c 'import json,sys; x=json.load(sys.stdin); assert x=={"ok":False,"motivo":"prerrequisito"}; print(x)'
  fi
  k exec deploy/web -- wget -qO- http://127.0.0.1/metrics
  k logs -l app=api --tail=20 --prefix=true
  printf '\nDEPLOY_OK env=%s version=%s run=%s utc=%s api=%s web=%s\n' "$env" "$version" "$run" "$(date -u +%FT%TZ)" "$api" "$web"
elif [[ $mode == rollback && $env == prod ]]; then
  before=$(date -u +%FT%TZ); start=$(date +%s)
  restore() { k set env deployment/api ENROLLMENT_ENABLED=true; waitroll api; }
  trap restore EXIT
  k set env deployment/api ENROLLMENT_ENABLED=false; waitroll api
  # use port-forward and curl to record actual HTTP statuses through the frontend
  k port-forward service/web 18082:80 >/tmp/campus-forward.log 2>&1 & pf=$!
  trap 'kill "$pf" 2>/dev/null || true; restore' EXIT
  for i in {1..30}; do curl -fsS http://127.0.0.1:18082/health >/dev/null && break; sleep 1; done
  post() { curl -sS -o /tmp/campus-response.json -w '%{http_code}' -H 'Content-Type: application/json' -d '{"estudiante":"SCM-DEMO-ROLLBACK","aprobadas":[]}' http://127.0.0.1:18082/inscripciones; }
  code=$(post); test "$code" = 503; cat /tmp/campus-response.json; echo "HTTP $code"
  k logs -l app=api --tail=20 --prefix=true
  restore
  code=$(post); test "$code" = 200; cat /tmp/campus-response.json; echo "HTTP $code"
  curl -fsS http://127.0.0.1:18082/health
  printf '\nROLLBACK_OK simulated=true start=%s end=%s duration_seconds=%s\n' "$before" "$(date -u +%FT%TZ)" "$(( $(date +%s)-start ))"
  kill "$pf" 2>/dev/null || true; trap - EXIT
else exit 2; fi
