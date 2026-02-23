#!/usr/bin/env bash
set -uo pipefail

# ─────────────────────────────────────────────
# Verification Script for Todo App on Minikube
# Checks pod status, probes, and service connectivity
# ─────────────────────────────────────────────

PASS=0
FAIL=0

check() {
  local name="$1"
  local result="$2"
  if [ "$result" -eq 0 ]; then
    echo "  [PASS] $name"
    PASS=$((PASS + 1))
  else
    echo "  [FAIL] $name"
    FAIL=$((FAIL + 1))
  fi
}

echo "=== Todo App: Deployment Verification ==="
echo ""

# 1. Check Minikube status
echo "[1/6] Minikube cluster..."
minikube status --format='{{.Host}}' 2>/dev/null | grep -q "Running"
check "Minikube running" $?

# 2. Check pods are Running and Ready
echo ""
echo "[2/6] Pod status..."
BACKEND_READY=$(kubectl get pods -l app.kubernetes.io/name=todo-backend -o jsonpath='{.items[0].status.conditions[?(@.type=="Ready")].status}' 2>/dev/null)
[ "$BACKEND_READY" = "True" ]
check "Backend pod Ready" $?

FRONTEND_READY=$(kubectl get pods -l app.kubernetes.io/name=todo-frontend -o jsonpath='{.items[0].status.conditions[?(@.type=="Ready")].status}' 2>/dev/null)
[ "$FRONTEND_READY" = "True" ]
check "Frontend pod Ready" $?

# 3. Check backend health endpoint
echo ""
echo "[3/6] Backend health probes..."

# Try port-forward briefly to test
kubectl port-forward svc/todo-backend 18000:8000 &> /dev/null &
PF_PID=$!
sleep 3

HEALTH_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:18000/health 2>/dev/null || echo "000")
[ "$HEALTH_CODE" = "200" ]
check "Backend /health returns 200 (got $HEALTH_CODE)" $?

READY_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:18000/ready 2>/dev/null || echo "000")
[ "$READY_CODE" = "200" ]
check "Backend /ready returns 200 (got $READY_CODE)" $?

kill $PF_PID 2>/dev/null || true
wait $PF_PID 2>/dev/null || true

# 4. Check frontend serves content
echo ""
echo "[4/6] Frontend serving..."
kubectl port-forward svc/todo-frontend 13000:3000 &> /dev/null &
PF_PID=$!
sleep 3

FRONTEND_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:13000 2>/dev/null || echo "000")
[ "$FRONTEND_CODE" = "200" ]
check "Frontend returns 200 (got $FRONTEND_CODE)" $?

kill $PF_PID 2>/dev/null || true
wait $PF_PID 2>/dev/null || true

# 5. Check Helm releases
echo ""
echo "[5/6] Helm releases..."
helm status todo-backend &> /dev/null
check "Helm release: todo-backend" $?

helm status todo-frontend &> /dev/null
check "Helm release: todo-frontend" $?

# 6. Check services exist
echo ""
echo "[6/6] Kubernetes services..."
kubectl get svc todo-backend &> /dev/null
check "Service: todo-backend" $?

kubectl get svc todo-frontend &> /dev/null
check "Service: todo-frontend" $?

# Summary
echo ""
echo "=== Results ==="
TOTAL=$((PASS + FAIL))
echo "  Total:  $TOTAL"
echo "  Passed: $PASS"
echo "  Failed: $FAIL"
echo ""

if [ $FAIL -eq 0 ]; then
  echo "  STATUS: ALL CHECKS PASSED"
  exit 0
else
  echo "  STATUS: $FAIL CHECK(S) FAILED"
  echo ""
  echo "  Troubleshooting:"
  echo "    kubectl get pods"
  echo "    kubectl logs deployment/todo-backend"
  echo "    kubectl logs deployment/todo-frontend"
  echo "    kubectl describe pod <pod-name>"
  exit 1
fi
