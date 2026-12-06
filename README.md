# Wisecow on Kubernetes (Accuknox DevOps Trainee Assessment)

Containerised [Wisecow](https://github.com/nyrahul/wisecow) app with Kubernetes manifests, TLS, and a GitHub Actions CI/CD pipeline.

## Layout

| Path | Purpose |
|---|---|
| `wisecow.sh` | Application source |
| `Dockerfile` | Non-root Ubuntu 22.04 image (fortune-mod, cowsay, netcat) |
| `k8s/deployment.yaml` | 2-replica Deployment with probes and resource limits |
| `k8s/service.yaml` | ClusterIP Service (80 -> 4499) |
| `k8s/create-tls-secret.sh` | Optional manual self-signed TLS secret |
| `k8s/ingress-tls.yaml` | cert-manager ClusterIssuer + NGINX Ingress with TLS (`wisecow-tls` secret) |
| `.github/workflows/ci-cd.yaml` | Build, push to GHCR, deploy |
| `problem2/system_health.py` | Linux CPU/memory/disk/process monitor with alerts |
| `problem2/app_health_checker.py` | HTTP UP/DOWN application checker |

## Run locally

```bash
docker build -t wisecow .
docker run -p 4499:4499 wisecow
curl http://localhost:4499
```

## Deploy to Kubernetes (with TLS)

```bash
# one-time cluster prerequisites
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/kind/deploy.yaml
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/latest/download/cert-manager.yaml

# the app (edit image in deployment.yaml to ghcr.io/<your-user>/wisecow:latest first)
kubectl apply -f k8s/
echo "127.0.0.1 wisecow.local" | sudo tee -a /etc/hosts
curl -k https://wisecow.local
```

TLS is terminated at the Ingress using a certificate issued by cert-manager
(self-signed here; swap the issuer for Let's Encrypt in production). HTTP is redirected to HTTPS.

## CI/CD

On every push to `main` the workflow:
1. **build-and-push** builds the Docker image and pushes it to `ghcr.io/<owner>/wisecow` (tags `latest` and the commit SHA).
2. **deploy** (continuous deployment) applies the manifests to your cluster with the new image tag, if the repository secret `KUBE_CONFIG` (base64 kubeconfig) is set. The workflow rewrites the `image:` line automatically, so `OWNER` in `deployment.yaml` is just a placeholder.
3. **e2e-test** spins up a throw-away kind cluster, installs ingress-nginx and cert-manager, deploys Wisecow and verifies that `https://wisecow.local` serves the app over TLS.

Pull requests build the image without pushing. If your cluster pulls from GHCR, make the package public (Packages > wisecow > Package settings) or add an image pull secret.

An alternative to cert-manager is `k8s/create-tls-secret.sh`, which creates the `wisecow-tls` secret from a self-signed OpenSSL certificate.

## Problem 2 scripts

```bash
python3 problem2/system_health.py --cpu 80 --mem 80 --disk 80 --procs 300 [--interval 30]
python3 problem2/app_health_checker.py http://localhost:4499 [--interval 10]
```

Both exit non-zero when an alert/DOWN is detected, so they work in cron or CI.
