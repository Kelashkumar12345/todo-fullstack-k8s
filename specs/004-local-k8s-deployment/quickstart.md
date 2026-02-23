# Quickstart: Local Kubernetes Deployment

**Feature**: 004-local-k8s-deployment
**Date**: 2026-02-18

## Prerequisites

1. **Docker Desktop** 4.53+ installed and running (4+ CPUs, 8GB+ memory allocated)
2. **Minikube** installed (`brew install minikube` / `choco install minikube` / [minikube.sigs.k8s.io](https://minikube.sigs.k8s.io/docs/start/))
3. **Helm v3** installed (`brew install helm` / `choco install kubernetes-helm`)
4. **Environment variables** set in your shell:
   ```bash
   export DATABASE_URL="postgresql://user:pass@host/dbname?sslmode=require"
   export BETTER_AUTH_SECRET="your-secret-key"
   export OPENAI_API_KEY="sk-..."
   ```

## Quick Deploy (3 commands)

```bash
# 1. Start cluster
bash scripts/minikube-setup.sh

# 2. Build images + deploy
bash scripts/helm-deploy.sh

# 3. Verify everything works
bash scripts/verify.sh
```

## Manual Step-by-Step

### 1. Start Minikube

```bash
minikube start --driver=docker --cpus=4 --memory=8192
```

### 2. Point Docker to Minikube

```bash
eval $(minikube docker-env)
```

### 3. Build Docker Images

```bash
docker build -t todo-backend:latest -f docker/backend/Dockerfile ./backend
docker build -t todo-frontend:latest -f docker/frontend/Dockerfile ./frontend
```

### 4. Create Kubernetes Secrets

```bash
kubectl create secret generic todo-backend-secrets \
  --from-literal=DATABASE_URL="$DATABASE_URL" \
  --from-literal=BETTER_AUTH_SECRET="$BETTER_AUTH_SECRET" \
  --from-literal=OPENAI_API_KEY="$OPENAI_API_KEY"

kubectl create secret generic todo-frontend-secrets \
  --from-literal=DATABASE_URL="$DATABASE_URL" \
  --from-literal=BETTER_AUTH_SECRET="$BETTER_AUTH_SECRET"
```

### 5. Install Helm Charts

```bash
helm install todo-backend ./charts/todo-backend \
  --set image.pullPolicy=Never

helm install todo-frontend ./charts/todo-frontend \
  --set image.pullPolicy=Never
```

### 6. Wait for Pods

```bash
kubectl rollout status deployment/todo-backend --timeout=90s
kubectl rollout status deployment/todo-frontend --timeout=90s
kubectl get pods
```

### 7. Access the Application

```bash
# Port-forward backend (for frontend API calls)
kubectl port-forward svc/todo-backend 8000:8000 &

# Get frontend URL
minikube service todo-frontend --url
# Or port-forward frontend too:
kubectl port-forward svc/todo-frontend 3000:3000 &
```

Open the frontend URL in your browser. Login, create tasks, use the chatbot.

## Teardown

```bash
helm uninstall todo-frontend
helm uninstall todo-backend
kubectl delete secret todo-backend-secrets todo-frontend-secrets
minikube stop
# Full cleanup:
minikube delete
```

## AI DevOps Tool Commands (Optional)

| Task | AI Tool Command | Standard CLI Fallback |
|------|----------------|----------------------|
| Generate backend Dockerfile | `docker ai "create Dockerfile for FastAPI with uvicorn"` | Write `docker/backend/Dockerfile` manually |
| Build backend image | `docker ai "build todo-backend from docker/backend/Dockerfile"` | `docker build -t todo-backend:latest -f docker/backend/Dockerfile ./backend` |
| Generate Helm chart | `kubectl-ai "create Helm chart for FastAPI with secrets"` | Write chart files manually under `charts/todo-backend/` |
| Debug crashing pod | `kubectl-ai "why is todo-backend pod crashing"` | `kubectl logs deployment/todo-backend` + `kubectl describe pod <name>` |
| Cluster health check | `kagent "analyze cluster health"` | `kubectl top pods` + `kubectl get events --sort-by=.metadata.creationTimestamp` |
| Optimize resources | `kagent "optimize resource allocation"` | Review `kubectl top pods` and adjust `resources` in `values.yaml` |

## Troubleshooting

**Pod stuck in ImagePullBackOff**: Ensure you ran `eval $(minikube docker-env)` before building images and `imagePullPolicy: Never` is set.

**Backend pod CrashLoopBackOff**: Check `kubectl logs deployment/todo-backend`. Usually DATABASE_URL is invalid or Neon DB is unreachable.

**Frontend shows connection error**: Ensure backend port-forward is running (`kubectl port-forward svc/todo-backend 8000:8000`).

**CORS errors in browser console**: Verify FRONTEND_URL and CORS_ORIGINS env vars on the backend match the URL you're accessing the frontend from.
