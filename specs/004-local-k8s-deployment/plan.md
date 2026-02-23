# Implementation Plan: Local Kubernetes Deployment

**Branch**: `004-local-k8s-deployment` | **Date**: 2026-02-18 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/004-local-k8s-deployment/spec.md`

## Summary

Deploy the existing Phase 2/3 Todo Chatbot application (Next.js 16 frontend + FastAPI backend + Neon PostgreSQL + Better Auth JWT + OpenAI Agents chatbot) on a local Minikube Kubernetes cluster. The deployment adds Dockerfiles, Helm charts, Kubernetes secret definitions, and automation scripts without modifying any application code. AI DevOps tools (Gordon, kubectl-ai, Kagent) are preferred with standard CLI fallbacks.

## Technical Context

**Language/Version**: TypeScript (Node 20) for frontend, Python 3.12 for backend
**Primary Dependencies**: Docker Desktop 4.53+, Minikube (Docker driver), Helm v3, Gordon AI, kubectl-ai, Kagent
**Storage**: Neon PostgreSQL (external; accessed via DATABASE_URL)
**Testing**: Manual verification via curl, kubectl, browser; shell scripts for automated checks
**Target Platform**: Local Minikube cluster (Linux containers on Docker Desktop)
**Project Type**: Web application (frontend + backend monorepo) with deployment-only additions
**Performance Goals**: Pods Ready within 90 seconds; full deploy under 10 minutes
**Constraints**: No app logic changes; secrets never in code; images < 500MB (frontend) / 300MB (backend)
**Scale/Scope**: Single-node local cluster; 1 replica per service; developer workstation deployment

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| # | Principle | Status | Notes |
|---|-----------|--------|-------|
| I | Container-First Deployment | PASS | Multi-stage Dockerfiles at `docker/frontend/Dockerfile` and `docker/backend/Dockerfile`; images tagged `todo-frontend:latest`, `todo-backend:latest` |
| II | AI-Assisted DevOps | PASS | Gordon for Dockerfile generation/builds, kubectl-ai for Helm scaffolding, Kagent for post-deploy analysis; CLI fallbacks documented per task |
| III | Helm-Packaged Releases | PASS | Two charts under `charts/todo-frontend/` and `charts/todo-backend/` with Chart.yaml, values.yaml, templates/ |
| IV | Secrets Never in Code | PASS | All secrets via Kubernetes Secret objects; `deployment/secrets.yaml.example` documents keys without values |
| V | External Database Connectivity | PASS | Neon PostgreSQL stays external; DATABASE_URL injected via K8s Secret; pool_size=5, pool_pre_ping=True already in backend |
| VI | Local-Only Cluster | PASS | Minikube with `--driver=docker --cpus=4 --memory=8192`; access via `minikube service` or port-forward |
| VII | Health-Observable Services | PASS | Backend: `/health` (liveness) + `/ready` (readiness); Frontend: TCP probe on port 3000 |

**Gate Result**: ALL PASS -- proceed to Phase 0.

## Project Structure

### Documentation (this feature)

```text
specs/004-local-k8s-deployment/
├── plan.md              # This file
├── research.md          # Phase 0: technology decisions
├── data-model.md        # Phase 1: deployment entity model
├── quickstart.md        # Phase 1: developer quick start guide
├── contracts/           # Phase 1: Helm values contracts
│   ├── frontend-values.yaml
│   └── backend-values.yaml
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root -- Phase 4 additions only)

```text
docker/
├── frontend/
│   ├── Dockerfile           # Multi-stage Next.js build
│   └── .dockerignore        # Exclude node_modules, .next, .git
├── backend/
│   ├── Dockerfile           # Multi-stage FastAPI build
│   └── .dockerignore        # Exclude venv, __pycache__, .git

charts/
├── todo-frontend/
│   ├── Chart.yaml           # Chart metadata (name, version, appVersion)
│   ├── values.yaml          # Default config (image, replicas, ports, probes)
│   └── templates/
│       ├── deployment.yaml  # Frontend Deployment with probes + env
│       ├── service.yaml     # NodePort Service on port 3000
│       └── _helpers.tpl     # Template helpers (labels, selectors)
├── todo-backend/
│   ├── Chart.yaml
│   ├── values.yaml
│   └── templates/
│       ├── deployment.yaml  # Backend Deployment with probes + env from secrets
│       ├── service.yaml     # ClusterIP Service on port 8000
│       ├── secret.yaml      # Kubernetes Secret template for sensitive env vars
│       └── _helpers.tpl

scripts/
├── minikube-setup.sh        # Start Minikube + configure Docker env
├── helm-deploy.sh           # Build images + create secrets + helm install
└── verify.sh                # Check pods, probes, services, connectivity

deployment/
└── secrets.yaml.example     # Documents required secret keys (no values)
```

**Structure Decision**: Deployment-only additions alongside existing `frontend/` and `backend/` directories. No changes to application source trees. The `docker/`, `charts/`, `scripts/`, and `deployment/` directories are all new Phase 4 additions.

---

## Phase 1: Environment & Tool Setup

### Task 1. Verify Prerequisites & Start Minikube

**Description**: Confirm Docker Desktop, Minikube, and Helm are installed. Start a Minikube cluster with the required resource allocation. This is the foundation for all subsequent tasks.

**Files**: `scripts/minikube-setup.sh` (create)

**Primary Tool**: Minikube CLI
**AI Alternative**: `kubectl-ai "check minikube status and start if needed"`

**Commands**:
```bash
# Verify tools
docker --version
minikube version
helm version

# Start cluster
minikube start --driver=docker --cpus=4 --memory=8192 --kubernetes-version=stable

# Verify
minikube status
kubectl cluster-info
```

**Depends on**: None
**Complexity**: S
**Verification**: `minikube status` shows Running; `kubectl get nodes` shows Ready

---

### Task 2. Configure Minikube Docker Environment

**Description**: Point the local Docker CLI to Minikube's internal Docker daemon so images built locally are available to the cluster without a registry push. This is critical -- without it, Kubernetes cannot find the locally-built images.

**Files**: None (shell environment only, captured in `scripts/minikube-setup.sh`)

**Primary Tool**: Minikube CLI

**Commands**:
```bash
# Point Docker CLI to Minikube's daemon
eval $(minikube docker-env)

# Verify: docker images now shows Minikube's images (k8s.gcr.io/*)
docker images | head -10
```

**Depends on**: Task 1
**Complexity**: S
**Verification**: `docker images` shows Kubernetes system images (pause, coredns, etc.)

---

## Phase 2: Containerization

### Task 3. Create Backend Dockerfile

**Description**: Write a multi-stage Dockerfile for the FastAPI backend. Stage 1 installs dependencies. Stage 2 copies app code and runs uvicorn. Target image size under 300MB. PORT defaults to 8000 but is configurable via environment variable.

**Files**: `docker/backend/Dockerfile` (create), `docker/backend/.dockerignore` (create)

**Primary Tool**: Gordon AI
**AI Command**: `docker ai "create optimized multi-stage Dockerfile for Python FastAPI app with requirements.txt, uvicorn on port 8000"`
**Fallback**: Write Dockerfile manually

**Dockerfile Strategy**:
- Base: `python:3.12-slim`
- Stage 1 (builder): Install dependencies into a venv
- Stage 2 (runtime): Copy venv + app code, expose PORT, run uvicorn
- `.dockerignore`: Exclude `venv/`, `__pycache__/`, `.git/`, `.env`, `*.pyc`, `todo.db`

**Depends on**: None (can start in parallel with Task 1)
**Complexity**: M
**Verification**: `docker build -t todo-backend:latest -f docker/backend/Dockerfile ./backend` succeeds; `docker images todo-backend` shows size < 300MB

---

### Task 4. Create Frontend Dockerfile

**Description**: Write a multi-stage Dockerfile for the Next.js frontend. Stage 1 installs deps and runs `next build`. Stage 2 uses a minimal Node image with the standalone output. Requires `output: 'standalone'` in next.config.ts. Target image size under 500MB.

**Files**: `docker/frontend/Dockerfile` (create), `docker/frontend/.dockerignore` (create)

**Primary Tool**: Gordon AI
**AI Command**: `docker ai "create multi-stage Dockerfile for Next.js 16 app with standalone output and node server"`
**Fallback**: Write Dockerfile manually

**Dockerfile Strategy**:
- Base: `node:20-alpine`
- Stage 1 (deps): Copy package.json + lock, run `npm ci`
- Stage 2 (builder): Copy source, run `npm run build`
- Stage 3 (runner): Copy `.next/standalone` + `.next/static` + `public`, run `node server.js`
- `.dockerignore`: Exclude `node_modules/`, `.next/`, `.git/`, `.env*`

**Important**: Next.js standalone output requires adding `output: 'standalone'` to `next.config.ts`. This is a build configuration change (not app logic), and is necessary for Docker deployment.

**Depends on**: None (can start in parallel with Task 3)
**Complexity**: M
**Verification**: `docker build -t todo-frontend:latest -f docker/frontend/Dockerfile ./frontend` succeeds; `docker images todo-frontend` shows size < 500MB

---

### Task 5. Build & Test Images Locally

**Description**: Build both Docker images inside Minikube's Docker daemon and verify they run correctly as standalone containers. This validates containerization before Kubernetes deployment.

**Files**: None (uses Dockerfiles from Tasks 3-4)

**Primary Tool**: Gordon AI
**AI Command**: `docker ai "build and test todo-backend image"` / `docker ai "run todo-frontend image and verify"`
**Fallback**: Standard docker build/run

**Commands**:
```bash
# Ensure Minikube Docker env
eval $(minikube docker-env)

# Build images
docker build -t todo-backend:latest -f docker/backend/Dockerfile ./backend
docker build -t todo-frontend:latest -f docker/frontend/Dockerfile ./frontend

# Test backend (quick smoke test)
docker run --rm -e DATABASE_URL="$DATABASE_URL" -e BETTER_AUTH_SECRET="$BETTER_AUTH_SECRET" -e PORT=8000 -p 8000:8000 --name test-backend todo-backend:latest &
sleep 5
curl http://localhost:8000/health
docker stop test-backend

# Test frontend (quick smoke test)
docker run --rm -e HOSTNAME=0.0.0.0 -p 3000:3000 --name test-frontend todo-frontend:latest &
sleep 10
curl -s http://localhost:3000 | head -5
docker stop test-frontend
```

**Depends on**: Tasks 2, 3, 4
**Complexity**: M
**Verification**: Backend `/health` returns 200; frontend returns HTML

---

## Phase 3: Helm Chart Generation

### Task 6. Create Backend Helm Chart Structure

**Description**: Create the Helm chart for the backend service. This defines the Kubernetes Deployment, Service, and Secret resources with configurable values for image, replicas, ports, env vars, and probes.

**Files**:
- `charts/todo-backend/Chart.yaml` (create)
- `charts/todo-backend/values.yaml` (create)
- `charts/todo-backend/templates/_helpers.tpl` (create)
- `charts/todo-backend/templates/deployment.yaml` (create)
- `charts/todo-backend/templates/service.yaml` (create)
- `charts/todo-backend/templates/secret.yaml` (create)

**Primary Tool**: kubectl-ai
**AI Command**: `kubectl-ai "create Helm chart for FastAPI backend with secret env vars DATABASE_URL, BETTER_AUTH_SECRET, OPENAI_API_KEY, readiness probe on /ready, liveness probe on /health, port 8000, 1 replica, rolling update"`
**Fallback**: Write chart files manually

**Key Design Decisions**:
- Service type: ClusterIP (only frontend needs external access)
- Secret: Template creates a K8s Secret from values; env vars reference secretKeyRef
- Probes: readinessProbe HTTP GET `/ready` (initialDelaySeconds: 10, periodSeconds: 10); livenessProbe HTTP GET `/health` (initialDelaySeconds: 15, periodSeconds: 20)
- Environment: PORT=8000, FRONTEND_URL (set to frontend service URL), CORS_ORIGINS (frontend service URL)
- Strategy: RollingUpdate with maxSurge=1, maxUnavailable=0

**Depends on**: None (chart definition is independent of image building)
**Complexity**: M
**Verification**: `helm lint ./charts/todo-backend` passes; `helm template ./charts/todo-backend` renders valid YAML

---

### Task 7. Create Frontend Helm Chart Structure

**Description**: Create the Helm chart for the frontend service. This defines the Kubernetes Deployment and Service. The frontend needs NEXT_PUBLIC_API_URL set at build time (baked into the image) or at runtime via a proxy pattern.

**Files**:
- `charts/todo-frontend/Chart.yaml` (create)
- `charts/todo-frontend/values.yaml` (create)
- `charts/todo-frontend/templates/_helpers.tpl` (create)
- `charts/todo-frontend/templates/deployment.yaml` (create)
- `charts/todo-frontend/templates/service.yaml` (create)

**Primary Tool**: kubectl-ai
**AI Command**: `kubectl-ai "create Helm chart for Next.js frontend, NodePort service on port 3000, TCP readiness probe, 1 replica, rolling update"`
**Fallback**: Write chart files manually

**Key Design Decisions**:
- Service type: NodePort (enables `minikube service` access from host)
- Probes: readinessProbe TCP port 3000 (initialDelaySeconds: 10, periodSeconds: 10); livenessProbe TCP port 3000 (initialDelaySeconds: 15, periodSeconds: 20)
- Environment: NEXT_PUBLIC_API_URL must point to the backend. Since Next.js bakes NEXT_PUBLIC_* at build time, the runtime approach is: set the backend service URL to be accessible from the browser (via minikube service or port-forward), and configure the frontend to use it
- The frontend also needs DATABASE_URL and BETTER_AUTH_SECRET for its server-side auth (Better Auth uses pg pool directly)
- Strategy: RollingUpdate with maxSurge=1, maxUnavailable=0

**Depends on**: None (chart definition is independent)
**Complexity**: M
**Verification**: `helm lint ./charts/todo-frontend` passes; `helm template ./charts/todo-frontend` renders valid YAML

---

### Task 8. Create Secrets Example File

**Description**: Create a secrets example file documenting all required secret keys with placeholder values. This serves as documentation for developers without ever containing real secrets.

**Files**: `deployment/secrets.yaml.example` (create)

**Primary Tool**: Manual (simple documentation file)

**Content**: Documents these keys:
- `DATABASE_URL`: Neon PostgreSQL connection string
- `BETTER_AUTH_SECRET`: JWT signing secret shared between frontend and backend
- `OPENAI_API_KEY`: OpenAI API key for chatbot
- `FRONTEND_URL`: URL where frontend is accessible (for backend CORS)

**Depends on**: None
**Complexity**: S
**Verification**: File exists and lists all required keys

---

## Phase 4: Secrets & Configuration Management

### Task 9. Create Kubernetes Secrets

**Description**: Create Kubernetes Secret objects containing actual environment variable values. These are NOT committed to Git -- they are created at deploy time from the developer's local environment variables.

**Files**: Captured in `scripts/helm-deploy.sh`

**Primary Tool**: kubectl CLI

**Commands**:
```bash
# Create secret for backend
kubectl create secret generic todo-backend-secrets \
  --from-literal=DATABASE_URL="$DATABASE_URL" \
  --from-literal=BETTER_AUTH_SECRET="$BETTER_AUTH_SECRET" \
  --from-literal=OPENAI_API_KEY="$OPENAI_API_KEY"

# Create secret for frontend (needs DB + auth secret for server-side Better Auth)
kubectl create secret generic todo-frontend-secrets \
  --from-literal=DATABASE_URL="$DATABASE_URL" \
  --from-literal=BETTER_AUTH_SECRET="$BETTER_AUTH_SECRET"
```

**Alternative**: Secrets can also be passed via Helm `--set` flags, but `kubectl create secret` is more explicit and avoids secrets appearing in Helm release history.

**Depends on**: Task 1 (cluster running)
**Complexity**: S
**Verification**: `kubectl get secrets` shows both secrets; `kubectl describe secret todo-backend-secrets` shows correct keys

---

## Phase 5: Deployment & Service Exposure

### Task 10. Deploy Backend via Helm

**Description**: Install the backend Helm chart, referencing the pre-created secret. Verify the pod starts and passes readiness checks.

**Files**: None (uses chart from Task 6)

**Primary Tool**: Helm CLI
**AI Alternative**: `kubectl-ai "install todo-backend helm chart and verify pod ready"`

**Commands**:
```bash
helm install todo-backend ./charts/todo-backend \
  --set image.repository=todo-backend \
  --set image.tag=latest \
  --set image.pullPolicy=Never

# Wait for pod to be ready
kubectl rollout status deployment/todo-backend --timeout=90s
```

**Note**: `image.pullPolicy=Never` is critical -- it tells Kubernetes to use the locally-built image from Minikube's Docker daemon instead of trying to pull from a registry.

**Depends on**: Tasks 5 (images built), 6 (chart created), 9 (secrets created)
**Complexity**: S
**Verification**: `kubectl get pods` shows todo-backend Running/Ready 1/1; `kubectl logs deployment/todo-backend` shows no errors

---

### Task 11. Determine Backend Service URL

**Description**: Get the backend service's cluster-internal URL and NodePort/external URL. The frontend needs to know how to reach the backend -- both from server-side (within cluster) and client-side (from browser on host).

**Files**: None (informational, feeds into Task 12)

**Primary Tool**: kubectl CLI

**Commands**:
```bash
# Cluster-internal URL (for frontend server-side in-cluster calls)
echo "http://todo-backend:8000"

# External URL (for browser client-side calls from host)
minikube service todo-backend --url 2>/dev/null || \
  echo "Use: kubectl port-forward svc/todo-backend 8000:8000"
```

**Design Note**: The frontend's `NEXT_PUBLIC_API_URL` is baked at build time. For local Minikube, we need to either:
1. Build the frontend image with `NEXT_PUBLIC_API_URL` pointing to `http://localhost:8000` and then port-forward the backend
2. Or use a runtime rewrite in Next.js config to proxy `/api` to the backend service

Approach (1) is simpler and avoids modifying app logic. The deploy script will port-forward the backend to `localhost:8000`.

**Depends on**: Task 10
**Complexity**: S
**Verification**: Backend service URL is reachable

---

### Task 12. Deploy Frontend via Helm

**Description**: Install the frontend Helm chart. The frontend image was built with `NEXT_PUBLIC_API_URL=http://localhost:8000` (default in the code), so port-forwarding the backend to localhost:8000 will make API calls work from the browser.

**Files**: None (uses chart from Task 7)

**Primary Tool**: Helm CLI

**Commands**:
```bash
helm install todo-frontend ./charts/todo-frontend \
  --set image.repository=todo-frontend \
  --set image.tag=latest \
  --set image.pullPolicy=Never

# Wait for pod to be ready
kubectl rollout status deployment/todo-frontend --timeout=90s
```

**Depends on**: Tasks 5 (images built), 7 (chart created), 9 (secrets created)
**Complexity**: S
**Verification**: `kubectl get pods` shows todo-frontend Running/Ready 1/1

---

### Task 13. Expose Services & Configure Access

**Description**: Expose both services for browser access from the host machine. The frontend via `minikube service` or port-forward. The backend via port-forward to localhost:8000 so the frontend's API client works.

**Files**: Captured in `scripts/helm-deploy.sh`

**Primary Tool**: Minikube CLI / kubectl

**Commands**:
```bash
# Port-forward backend to localhost:8000 (background)
kubectl port-forward svc/todo-backend 8000:8000 &

# Get frontend URL via minikube service
minikube service todo-frontend --url
# Or port-forward frontend
kubectl port-forward svc/todo-frontend 3000:3000 &
```

**Depends on**: Tasks 10, 12
**Complexity**: S
**Verification**: `curl http://localhost:8000/health` returns 200; browser loads the frontend URL

---

## Phase 6: Verification, Debugging & Optimization

### Task 14. End-to-End Smoke Test

**Description**: Verify the full application flow: login, create task, use chatbot, delete task. This confirms all services communicate correctly through Kubernetes.

**Primary Tool**: Manual browser test + curl

**Test Steps**:
1. Open frontend URL in browser
2. Sign up / log in with test credentials
3. Create a task via the UI
4. Open the chatbot dialog and send "list my tasks"
5. Delete the task
6. Verify all operations succeed

**Depends on**: Task 13
**Complexity**: S
**Verification**: All CRUD + chatbot operations work; no console errors

---

### Task 15. Create Verification Script

**Description**: Write an automated verification script that checks pod status, probe health, service reachability, and API connectivity.

**Files**: `scripts/verify.sh` (create)

**Primary Tool**: bash + kubectl + curl

**Script Checks**:
1. All pods in Running state and Ready
2. Backend `/health` returns 200
3. Backend `/ready` returns 200 (DB connected)
4. Frontend serves HTML on port 3000
5. Backend CORS accepts frontend origin

**Depends on**: Task 13
**Complexity**: S
**Verification**: Script runs and reports all checks pass

---

### Task 16. Kagent Cluster Analysis (Optional)

**Description**: If Kagent is available, run cluster health analysis and resource optimization recommendations.

**Primary Tool**: Kagent
**AI Command**: `kagent "analyze cluster health and resource usage for todo-app deployment"`
**Fallback**: `kubectl top pods` + `kubectl describe nodes`

**Depends on**: Task 13
**Complexity**: S
**Verification**: Health report generated (or fallback metrics collected)

---

## Phase 7: Automation Scripts & Documentation

### Task 17. Create Minikube Setup Script

**Description**: Write `scripts/minikube-setup.sh` that starts Minikube with the correct configuration and configures the Docker environment.

**Files**: `scripts/minikube-setup.sh` (create)

**Depends on**: Task 1 (validated commands)
**Complexity**: S
**Verification**: Script runs successfully on a fresh environment

---

### Task 18. Create Helm Deploy Script

**Description**: Write `scripts/helm-deploy.sh` that builds images, creates secrets, installs Helm charts, and starts port-forwarding. Takes secret values from environment variables.

**Files**: `scripts/helm-deploy.sh` (create)

**Depends on**: Tasks 5, 9, 10, 12, 13 (validated commands from all deploy steps)
**Complexity**: M
**Verification**: Script deploys the full stack from scratch

---

### Task 19. Test Full Automation Flow

**Description**: Run the complete flow: `minikube-setup.sh` -> `helm-deploy.sh` -> `verify.sh` from a clean state.

**Depends on**: Tasks 17, 18, 15
**Complexity**: M
**Verification**: All three scripts complete successfully; app is accessible and functional

---

### Task 20. Document AI Tool Commands

**Description**: For each task, document the AI tool command and its CLI fallback in a reference section of the quickstart guide.

**Files**: `specs/004-local-k8s-deployment/quickstart.md` (create)

**Depends on**: All previous tasks
**Complexity**: S
**Verification**: Every AI command has a corresponding CLI fallback documented

---

## Critical Path Summary

**Must-complete-first (blocking)**:
1. Task 1: Start Minikube
2. Task 2: Configure Docker env
3. Tasks 3+4: Create Dockerfiles (parallel)
4. Task 5: Build & test images
5. Tasks 6+7: Create Helm charts (parallel)
6. Task 9: Create secrets
7. Tasks 10+12: Deploy via Helm
8. Task 13: Expose services

**Suggested first 4 tasks to start now**:
1. Task 3: Create Backend Dockerfile
2. Task 4: Create Frontend Dockerfile
3. Task 6: Create Backend Helm Chart
4. Task 7: Create Frontend Helm Chart

These four are independent of each other and of the cluster. They produce all the deployment artifacts. Tasks 1-2 (cluster setup) can run in parallel as well.

---

## Key Technical Decisions

### D1: Next.js NEXT_PUBLIC_API_URL Strategy

**Decision**: Keep the default `http://localhost:8000` baked into the frontend image and port-forward the backend to localhost:8000.

**Rationale**: This avoids modifying app logic (FR-010). The frontend code already defaults to `http://localhost:8000`. Port-forwarding is simple and reliable for local development.

**Alternatives considered**:
- Next.js rewrites to proxy API calls through the frontend -> Requires modifying next.config.ts (violates FR-010 spirit)
- Build-time injection with different NEXT_PUBLIC_API_URL -> Requires knowing the Minikube IP at build time (fragile)

### D2: Secret Management via kubectl create vs Helm --set

**Decision**: Use `kubectl create secret generic` before Helm install, reference existing secrets in Helm templates.

**Rationale**: Avoids secrets appearing in Helm release history (`helm get values`). More explicit and auditable. Helm templates reference `secretKeyRef` to the pre-created secret.

**Alternatives considered**:
- Helm `--set` flags -> Secrets visible in `helm get values` output
- Helm secret template -> Secrets stored in Helm release metadata

### D3: Frontend Needs DATABASE_URL and BETTER_AUTH_SECRET

**Decision**: The frontend image requires DATABASE_URL and BETTER_AUTH_SECRET as environment variables because Better Auth runs server-side with a direct PostgreSQL connection pool.

**Rationale**: The frontend's `lib/auth.ts` creates a `pg.Pool` directly to the database for session management. The session-token API route signs JWTs with BETTER_AUTH_SECRET. These are server-side operations in Next.js and need the secrets at runtime.

### D4: Image Pull Policy: Never

**Decision**: Use `imagePullPolicy: Never` in Kubernetes Deployments.

**Rationale**: Images are built inside Minikube's Docker daemon (via `eval $(minikube docker-env)`). There is no registry to pull from. Setting `Never` ensures Kubernetes uses the local image.

---

## Potential Pitfalls & Mitigations

| Pitfall | Mitigation |
|---------|------------|
| Gordon AI unavailable in region/tier | All AI commands have CLI fallbacks. Dockerfiles/charts are handwritten regardless. |
| Minikube cannot allocate 4 CPUs / 8GB | Setup script checks available resources and warns. Minimum: 2 CPUs / 4GB (reduced performance). |
| Next.js standalone output not configured | Task 4 adds `output: 'standalone'` to next.config.ts (build config, not app logic). |
| Neon DB unreachable from Minikube | Backend `/ready` probe fails, pod stays NotReady. Logs show connection error. Developer must verify network access. |
| CORS blocking frontend-to-backend calls | Backend CORS_ORIGINS env var set to frontend's access URL. FRONTEND_URL env var also set. |
| Images not found by Kubernetes | `eval $(minikube docker-env)` + `imagePullPolicy: Never` ensures local images are used. |

## Complexity Tracking

> No constitution violations. All principles satisfied.

| Decision | Justification |
|----------|--------------|
| `output: 'standalone'` added to next.config.ts | Required for Docker deployment of Next.js. This is a build optimization setting, not app logic. Constitution Principle I (Container-First) mandates containerization, which requires standalone output. |
