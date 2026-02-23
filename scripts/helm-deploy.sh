#!/usr/bin/env bash
set -euo pipefail

# ─────────────────────────────────────────────
# Helm Deploy Script for Todo App
# Builds images, creates secrets, installs Helm charts
# ─────────────────────────────────────────────

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "=== Todo App: Helm Deploy ==="
echo ""

# Validate required environment variables
echo "[1/6] Validating environment variables..."
MISSING_VARS=()
if [ -z "${DATABASE_URL:-}" ]; then MISSING_VARS+=("DATABASE_URL"); fi
if [ -z "${BETTER_AUTH_SECRET:-}" ]; then MISSING_VARS+=("BETTER_AUTH_SECRET"); fi
if [ -z "${OPENAI_API_KEY:-}" ]; then MISSING_VARS+=("OPENAI_API_KEY"); fi

if [ ${#MISSING_VARS[@]} -gt 0 ]; then
  echo "ERROR: Missing required environment variables:"
  for var in "${MISSING_VARS[@]}"; do
    echo "  - $var"
  done
  echo ""
  echo "Set them before running this script:"
  echo "  export DATABASE_URL=\"postgresql://...\""
  echo "  export BETTER_AUTH_SECRET=\"your-secret\""
  echo "  export OPENAI_API_KEY=\"sk-...\""
  exit 1
fi
echo "  All required variables set."
echo ""

# Configure Minikube Docker environment
echo "[2/6] Configuring Minikube Docker environment..."
eval $(minikube docker-env)
echo "  Docker CLI pointing to Minikube daemon."
echo ""

# Build Docker images
echo "[3/6] Building Docker images..."
echo "  Building todo-backend..."
docker build -t todo-backend:latest -f "$REPO_ROOT/docker/backend/Dockerfile" "$REPO_ROOT/backend"
echo ""
echo "  Building todo-frontend..."
docker build -t todo-frontend:latest -f "$REPO_ROOT/docker/frontend/Dockerfile" "$REPO_ROOT/frontend"
echo ""

# Show image sizes
echo "  Image sizes:"
docker images todo-backend --format "    todo-backend:  {{.Size}}"
docker images todo-frontend --format "    todo-frontend: {{.Size}}"
echo ""

# Create Kubernetes secrets (skip if already exist)
echo "[4/6] Creating Kubernetes secrets..."
if kubectl get secret todo-backend-secrets &> /dev/null; then
  echo "  todo-backend-secrets already exists (delete with: kubectl delete secret todo-backend-secrets)"
else
  kubectl create secret generic todo-backend-secrets \
    --from-literal=DATABASE_URL="$DATABASE_URL" \
    --from-literal=BETTER_AUTH_SECRET="$BETTER_AUTH_SECRET" \
    --from-literal=OPENAI_API_KEY="$OPENAI_API_KEY"
  echo "  Created todo-backend-secrets"
fi

if kubectl get secret todo-frontend-secrets &> /dev/null; then
  echo "  todo-frontend-secrets already exists (delete with: kubectl delete secret todo-frontend-secrets)"
else
  kubectl create secret generic todo-frontend-secrets \
    --from-literal=DATABASE_URL="$DATABASE_URL" \
    --from-literal=BETTER_AUTH_SECRET="$BETTER_AUTH_SECRET"
  echo "  Created todo-frontend-secrets"
fi
echo ""

# Install Helm charts
echo "[5/6] Installing Helm charts..."
if helm status todo-backend &> /dev/null; then
  echo "  Upgrading todo-backend..."
  helm upgrade todo-backend "$REPO_ROOT/charts/todo-backend" --set image.pullPolicy=Never
else
  echo "  Installing todo-backend..."
  helm install todo-backend "$REPO_ROOT/charts/todo-backend" --set image.pullPolicy=Never
fi

if helm status todo-frontend &> /dev/null; then
  echo "  Upgrading todo-frontend..."
  helm upgrade todo-frontend "$REPO_ROOT/charts/todo-frontend" --set image.pullPolicy=Never
else
  echo "  Installing todo-frontend..."
  helm install todo-frontend "$REPO_ROOT/charts/todo-frontend" --set image.pullPolicy=Never
fi
echo ""

# Wait for rollout
echo "[6/6] Waiting for pods to be ready..."
kubectl rollout status deployment/todo-backend --timeout=90s
kubectl rollout status deployment/todo-frontend --timeout=90s
echo ""

# Show status
echo "=== Deployment Status ==="
kubectl get pods
echo ""
kubectl get services
echo ""

# Access instructions
echo "=== Access Instructions ==="
echo ""
echo "1. Port-forward backend (run in background):"
echo "   kubectl port-forward svc/todo-backend 8000:8000 &"
echo ""
echo "2. Access frontend:"
echo "   kubectl port-forward svc/todo-frontend 3000:3000 &"
echo "   Then open: http://localhost:3000"
echo ""
echo "   Or use minikube service:"
echo "   minikube service todo-frontend --url"
echo ""
echo "=== Deploy complete ==="
