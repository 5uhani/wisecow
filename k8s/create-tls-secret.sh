#!/usr/bin/env bash
# Alternative to cert-manager: create the TLS secret manually from a self-signed certificate.
set -euo pipefail
HOST="${1:-wisecow.local}"
openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -keyout tls.key -out tls.crt -subj "/CN=${HOST}" -addext "subjectAltName=DNS:${HOST}"
kubectl create secret tls wisecow-tls --cert=tls.crt --key=tls.key --dry-run=client -o yaml | kubectl apply -f -
rm -f tls.key tls.crt
echo "Secret wisecow-tls created for ${HOST}"
