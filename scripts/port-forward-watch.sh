#!/bin/bash
# Auto-restart kubectl port-forwards when they disconnect

echo "Starting port-forward watcher..."
echo "Frontend: http://localhost:3000"
echo "Backend:  http://localhost:8000"
echo "Press Ctrl+C to stop"
echo "---"

while true; do
  # Kill any existing port-forwards
  pkill -f "kubectl port-forward" 2>/dev/null
  sleep 1

  # Start both port-forwards in background
  kubectl port-forward svc/todo-frontend 3000:3000 &>/dev/null &
  PF_FRONTEND=$!
  kubectl port-forward svc/todo-backend 8000:8000 &>/dev/null &
  PF_BACKEND=$!

  echo "[$(date '+%H:%M:%S')] Port-forwards started (frontend=$PF_FRONTEND, backend=$PF_BACKEND)"

  # Wait until one of them dies
  wait $PF_FRONTEND $PF_BACKEND 2>/dev/null

  echo "[$(date '+%H:%M:%S')] Port-forward disconnected — restarting in 2s..."
  sleep 2
done
