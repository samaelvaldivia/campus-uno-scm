#!/usr/bin/env bash
# Run as root on a dedicated Ubuntu VPS after installing K3s; only once.
set -Eeuo pipefail
[[ $(id -u) == 0 ]]
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
read -rp 'GitHub package reader username: ' ghuser
read -rsp 'Classic PAT read:packages (not printed): ' ghtoken; echo
for env in stage prod; do
  ns=campus-$env
  [[ -f /root/$ns.pub ]]
  if kubectl get namespace "$ns" >/dev/null 2>&1; then echo "Namespace $ns exists; refusing to rotate or overwrite"; exit 1; fi
done
for env in stage prod; do
  ns=campus-$env
  kubectl create namespace "$ns"
  kubectl label namespace "$ns" pod-security.kubernetes.io/enforce=baseline
  cat <<YAML | kubectl -n "$ns" apply -f -
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: same-namespace-ingress}
spec:
  podSelector: {}
  policyTypes: [Ingress]
  ingress:
  - from: [{podSelector: {}}]
YAML
  pw=$(openssl rand -hex 24)
  kubectl -n "$ns" create secret generic campus-db --from-literal=password="$pw" --from-literal=url="postgresql://campus:$pw@db/campus"
  kubectl -n "$ns" create secret docker-registry ghcr --docker-server=ghcr.io --docker-username="$ghuser" --docker-password="$ghtoken"
  kubectl -n "$ns" create serviceaccount operator
  cat <<YAML | kubectl -n "$ns" apply -f -
apiVersion: v1
kind: Secret
metadata:
  name: operator-token
  annotations: {kubernetes.io/service-account.name: operator}
type: kubernetes.io/service-account-token
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: {name: operator}
rules:
- apiGroups: [""]
  resources: [services, pods, persistentvolumeclaims]
  verbs: [get, list, watch, create, update, patch, delete]
- apiGroups: [""]
  resources: [secrets]
  resourceNames: [campus-db, ghcr]
  verbs: [get]
- apiGroups: [""]
  resources: [pods/log]
  verbs: [get, list]
- apiGroups: [""]
  resources: [pods/exec, pods/portforward]
  verbs: [get, create]
- apiGroups: [apps]
  resources: [deployments, statefulsets, replicasets]
  verbs: [get, list, watch, create, update, patch, delete]
- apiGroups: [batch]
  resources: [jobs]
  verbs: [get, list, watch, create, update, patch, delete]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata: {name: operator}
subjects: [{kind: ServiceAccount, name: operator, namespace: $ns}]
roleRef: {apiGroup: rbac.authorization.k8s.io, kind: Role, name: operator}
YAML
  id "$ns" >/dev/null 2>&1 || useradd -m -s /bin/bash "$ns"
  home=$(getent passwd "$ns" | cut -d: -f6)
  install -d -m 700 -o "$ns" -g "$ns" "$home/.ssh" "$home/.kube"
  install -m 600 -o "$ns" -g "$ns" "/root/$ns.pub" "$home/.ssh/authorized_keys"
  token=''; for i in {1..30}; do
    token=$(kubectl -n "$ns" get secret operator-token -o jsonpath='{.data.token}' | base64 -d)
    [[ -n $token ]] && break; sleep 1
  done
  [[ -n $token ]]
  ca=$(kubectl -n "$ns" get secret operator-token -o jsonpath='{.data.ca\.crt}')
  umask 077
  cat > "$home/.kube/config" <<YAML
apiVersion: v1
kind: Config
clusters:
- name: local
  cluster: {server: 'https://127.0.0.1:6443', certificate-authority-data: '$ca'}
users:
- name: operator
  user: {token: '$token'}
contexts:
- name: $ns
  context: {cluster: local, user: operator, namespace: $ns}
current-context: $ns
YAML
  chown "$ns:$ns" "$home/.kube/config"; chmod 600 "$home/.kube/config"
  unset pw token ca
  kubectl auth can-i patch deployments -n "$ns" --as="system:serviceaccount:$ns:operator"
  other=campus-prod; [[ $env == prod ]] && other=campus-stage
  if kubectl auth can-i patch deployments -n "$other" --as="system:serviceaccount:$ns:operator"; then exit 1; fi
  echo "$ns ready (no secret printed)"
done
unset ghtoken
