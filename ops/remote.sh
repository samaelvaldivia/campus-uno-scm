#!/usr/bin/env bash
set -Eeuo pipefail
: "${SSH_HOST:?}" "${SSH_USER:?}" "${SSH_KEY:?}" "${SSH_KNOWN_HOSTS:?}"
[[ $SSH_HOST =~ ^[A-Za-z0-9.-]+$ && $SSH_USER =~ ^[a-z_][a-z0-9_-]*$ ]]
for arg in "$@"; do [[ $arg =~ ^[A-Za-z0-9._/@:-]+$ ]]; done
umask 077
folder=$(mktemp -d); trap 'rm -rf "$folder"' EXIT
printf '%s\n' "$SSH_KEY" > "$folder/key"
printf '%s\n' "$SSH_KNOWN_HOSTS" > "$folder/known"
sshargs=(-i "$folder/key" -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile="$folder/known" -o BatchMode=yes)
target="$SSH_USER@$SSH_HOST"
remote=$(ssh "${sshargs[@]}" "$target" 'mktemp -d')
[[ $remote =~ ^/tmp/tmp\.[A-Za-z0-9]+$ ]]
scp "${sshargs[@]}" -q -r ops/k8s ops/cloud.sh "$target:$remote/"
ssh "${sshargs[@]}" "$target" "bash '$remote/cloud.sh' $*; status=\$?; rm -rf '$remote'; exit \$status"
