#!/usr/bin/env bash
set -euo pipefail

# ─────────────────────────────────────────────
# Minikube Setup Script for Todo App
# Starts a local Kubernetes cluster with Docker driver
# ─────────────────────────────────────────────

REQUIRED_CPUS=4
REQUIRED_MEMORY=8192  # MB

echo "=== Todo App: Minikube Setup ==="
echo ""

# Check prerequisites
echo "[1/4] Checking prerequisites..."

if ! command -v docker &> /dev/null; then
  echo "ERROR: Docker is not installed. Install Docker Desktop first."
  exit 1
fi

if ! docker info &> /dev/null; then
  echo "ERROR: Docker is not running. Start Docker Desktop first."
  exit 1
fi

if ! command -v minikube &> /dev/null; then
  echo "ERROR: Minikube is not installed."
  echo "  Install: brew install minikube (macOS) or choco install minikube (Windows)"
  exit 1
fi

if ! command -v helm &> /dev/null; then
  echo "ERROR: Helm is not installed."
  echo "  Install: brew install helm (macOS) or choco install kubernetes-helm (Windows)"
  exit 1
fi

echo "  Docker:   $(docker --version | head -1)"
echo "  Minikube: $(minikube version --short 2>/dev/null || minikube version | head -1)"
echo "  Helm:     $(helm version --short 2>/dev/null || helm version | head -1)"
echo ""

# Check if Minikube is already running
echo "[2/4] Checking Minikube status..."
if minikube status --format='{{.Host}}' 2>/dev/null | grep -q "Running"; then
  echo "  Minikube is already running."
  echo "  To restart fresh: minikube delete && bash scripts/minikube-setup.sh"
else
  # Start Minikube
  echo "[3/4] Starting Minikube cluster..."
  echo "  Driver: docker"
  echo "  CPUs:   $REQUIRED_CPUS"
  echo "  Memory: ${REQUIRED_MEMORY}MB"
  echo ""

  minikube start \
    --driver=docker \
    --cpus=$REQUIRED_CPUS \
    --memory=$REQUIRED_MEMORY \
    --kubernetes-version=stable

  echo ""
fi

# Configure Docker environment
echo "[4/4] Configuring Docker environment..."
echo ""
echo "  Run this command in your terminal to point Docker CLI to Minikube:"
echo ""
echo "    eval \$(minikube docker-env)"
echo ""

# Verify
echo "=== Verification ==="
minikube status
echo ""
kubectl get nodes
echo ""
echo "=== Minikube setup complete ==="
