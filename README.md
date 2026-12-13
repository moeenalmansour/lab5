# AI381 Lab 5 starter · a working Lab 3 service

Dr. Tariq Al-Omari · AI381 Machine Learning Operations · JUST · Fall 2026/27

Use this only if your own Lab 3 repository is not working. It contains a complete Lab 3 solution for the
churn model: the tested FastAPI service and container from Lab 2, MLflow tracking with three candidates
(`src/train/experiment.py`), the promotion gate (`src/train/promote.py`), Docker Compose with MLflow, and the
training workflow that deploys to Azure Container Apps with OIDC. The full Lab 5 instructions, checkpoints
and rubric are on e-learning. If you use this starter, say so in your video.

## Run it
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt -r requirements-mlops.txt
python -m src.train.train && pytest -q
docker build -t churn-api:local .
```
For Lab 5 you need the image in GHCR: push to `main` once and let the `ci` workflow publish it, then make
the package public (GitHub → Packages → Package settings → Change visibility).

## What Lab 5 adds (your work)
- minikube with metrics-server; a `deploy/` folder: Deployment with probes, requests and limits, Service, HPA,
  Gateway API `HTTPRoute`, a restricted non-root security context
- Argo CD syncing `deploy/`; CI updates the image tag by commit; a bad rollout and a rollback
- `/metrics`, Prometheus and Grafana (install settings for minikube are in `monitoring/values.yaml`) with four panels, one SLO with an alert, a k6 or Locust load test
- An Evidently drift report and `COST.md` for the same setup on AKS

---

# Lab 5: Kubernetes, GitOps and observability

This repo started from the **AI381 Lab 5 starter kit** and adds everything needed to run the churn API on minikube.

## What was added

| Folder / file | What it is |
|---|---|
| `deploy/` | Kubernetes manifests that Argo CD syncs: Deployment (probes, requests/limits, non-root), Service, HPA, Gateway API (`GatewayClass`, `Gateway`, `HTTPRoute`), ServiceMonitor, Prometheus alert rule, Grafana dashboard ConfigMap |
| `argocd/application.yaml` | Argo CD Application that watches `deploy/` on `main` |
| `.github/workflows/ci.yml` | CI: test, build, scan, publish to GHCR, then commit the new image tag into `deploy/deployment.yaml` |
| `monitoring/` | `values.yaml` for kube-prometheus-stack and `churn-dashboard.json` (the Dashboard JSON, 4 panels) |
| `slo/SLO.md` | SLO: 95% of `/predict` requests under 250 ms |
| `loadtest/locustfile.py` | Locust load test used to trigger the HPA and the alert |
| `drift/` | Evidently drift report on deliberately shifted requests (`make_drift_report.py`, `drift_report.html`) |
| `COST.md` | Monthly cost estimate on AKS |

## How to reproduce

```bash
minikube start --driver=docker --cpus=4 --memory=6144 --addons=metrics-server

# Gateway API controller (Envoy Gateway)
helm install eg oci://docker.io/envoyproxy/gateway-helm --version v1.9.1 -n envoy-gateway-system --create-namespace

# Argo CD
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Prometheus + Grafana
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace -f monitoring/values.yaml

# Hand the deploy/ folder to Argo CD
kubectl apply -f argocd/application.yaml

# Reach the Gateway on 127.0.0.1 (keep this running)
minikube tunnel
```

## Load test and drift report

```bash
locust -f loadtest/locustfile.py --headless -u 100 -r 20 -t 4m --host http://127.0.0.1
python drift/make_drift_report.py
```

## Notes

- `replicas` is not set in the Deployment on purpose: the HPA owns the pod count. A fixed value made Argo CD `selfHeal` fight the HPA.
- The image tag in `deploy/deployment.yaml` is written by CI, so do not edit it by hand.
