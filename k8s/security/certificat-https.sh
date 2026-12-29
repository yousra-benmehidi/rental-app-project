#!/usr/bin/env bash
# Creates the self-signed HTTPS certificate of the gateway, as the Secret "immo-tls".
# The private key only exists in the cluster: it is never written in the repository.
set -euo pipefail

folder="$(mktemp -d)"
trap 'rm -rf "$folder"' EXIT
cd "$folder"

cat > openssl.cnf <<'CONF'
[req]
prompt = no
distinguished_name = name
x509_extensions = extensions
[name]
CN = localhost
[extensions]
subjectAltName = DNS:localhost, IP:127.0.0.1
basicConstraints = critical, CA:FALSE
extendedKeyUsage = serverAuth
CONF

openssl req -x509 -newkey rsa:2048 -nodes -days 365 -config openssl.cnf -keyout tls.key -out tls.crt 2>/dev/null

# In istio-system: the ingress gateway reads its certificate from its own namespace.
kubectl create secret tls immo-tls -n istio-system --cert=tls.crt --key=tls.key --dry-run=client -o yaml | kubectl apply -f -
