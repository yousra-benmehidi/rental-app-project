#!/usr/bin/env bash
# Creates the Secrets of a new cluster, with random passwords that are never displayed.
# Run it once, before "kubectl apply -f k8s/db/". It stops if a Secret already exists:
# changing the passwords later needs more steps (see README.md).
set -euo pipefail

for name in postgres-secret biens-secret visites-secret notifications-secret; do
  if [ -n "$(kubectl get secret "$name" --ignore-not-found -o name)" ]; then
    echo "$name already exists: nothing was changed."; exit 1
  fi
done

random() { openssl rand -hex "$1"; }
admin="$(random 16)"; biens="$(random 16)"; visites="$(random 16)"; notifications="$(random 16)"

# service_secret SERVICE PASSWORD : Django key and database address of one service
service_secret() {
  cat <<YAML
---
apiVersion: v1
kind: Secret
metadata:
  name: $1-secret
stringData:
  SECRET_KEY: "$(random 32)"
  DATABASE_URL: "postgres://$1_user:$2@postgres:5432/$1_db"
YAML
}

{
  cat <<YAML
apiVersion: v1
kind: Secret
metadata:
  name: postgres-secret
stringData:
  POSTGRES_USER: postgres
  POSTGRES_PASSWORD: "$admin"
  BIENS_DB_PASSWORD: "$biens"
  VISITES_DB_PASSWORD: "$visites"
  NOTIFICATIONS_DB_PASSWORD: "$notifications"
YAML
  service_secret biens "$biens"
  service_secret visites "$visites"
  service_secret notifications "$notifications"
} | kubectl create -f -
