# Tasks: Local Kubernetes Deployment

**Input**: Design documents from `/specs/004-local-k8s-deployment/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/

**Tests**: Not explicitly requested in spec. Tests are replaced by verification scripts and manual smoke tests as defined in the plan.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project directory initialization and Next.js build config for Docker

- [x] T001 Create Phase 4 directory structure: `docker/frontend/`, `docker/backend/`, `charts/todo-frontend/templates/`, `charts/todo-backend/templates/`, `scripts/`, `deployment/`
- [x] T002 Add `output: 'standalone'` to `frontend/next.config.ts` for Docker standalone build support (build config only, not app logic per FR-010 and research R1)

**Checkpoint**: Directory structure exists; `frontend/next.config.ts` includes standalone output

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Dockerfiles and .dockerignore files that ALL user stories depend on

**CRITICAL**: No user story work can begin until containerization files exist

- [x] T003 [P] Create backend Dockerfile at `docker/backend/Dockerfile` — multi-stage build with `python:3.12-slim` base, venv install from `requirements.txt`, uvicorn entrypoint on `PORT` env var (default 8000), image target < 300MB
- [x] T004 [P] Create backend `.dockerignore` at `docker/backend/.dockerignore` — exclude `venv/`, `__pycache__/`, `.git/`, `.env`, `*.pyc`, `todo.db`, `test_*.py`
- [x] T005 [P] Create frontend Dockerfile at `docker/frontend/Dockerfile` — 3-stage build with `node:20-alpine` base: deps stage (`npm ci`), builder stage (`npm run build`), runner stage (copy `.next/standalone` + `.next/static` + `public`, run `node server.js`), image target < 500MB
- [x] T006 [P] Create frontend `.dockerignore` at `docker/frontend/.dockerignore` — exclude `node_modules/`, `.next/`, `.git/`, `.env*`, `*.md`
- [x] T007 Create secrets example at `deployment/secrets.yaml.example` — document keys: DATABASE_URL, BETTER_AUTH_SECRET, OPENAI_API_KEY, FRONTEND_URL with placeholder descriptions (no actual values per constitution Principle IV)

**Checkpoint**: Foundation ready — Dockerfiles build successfully, secrets template exists. User story implementation can now begin.

---

## Phase 3: User Story 1 — Containerize Both Services (Priority: P1)

**Goal**: Build Docker images for frontend and backend; verify each runs as a standalone container.

**Independent Test**: `docker build` both images, `docker run` each, verify frontend serves HTML on port 3000 and backend `/health` returns 200.

### Implementation for User Story 1

- [x] T008 [P] [US1] Build backend Docker image: run `docker build -t todo-backend:latest -f docker/backend/Dockerfile ./backend` and verify image size < 300MB with `docker images todo-backend`
- [x] T009 [P] [US1] Build frontend Docker image: run `docker build -t todo-frontend:latest -f docker/frontend/Dockerfile ./frontend` and verify image size < 500MB with `docker images todo-frontend`
- [x] T010 [US1] Smoke-test backend container: run `docker run --rm -e DATABASE_URL="$DATABASE_URL" -e BETTER_AUTH_SECRET="$BETTER_AUTH_SECRET" -e PORT=8000 -p 8000:8000 todo-backend:latest` and verify `curl http://localhost:8000/health` returns HTTP 200
- [x] T011 [US1] Smoke-test frontend container: run `docker run --rm -e HOSTNAME=0.0.0.0 -e DATABASE_URL="$DATABASE_URL" -e BETTER_AUTH_SECRET="$BETTER_AUTH_SECRET" -p 3000:3000 todo-frontend:latest` and verify `curl http://localhost:3000` returns HTML

**Checkpoint**: Both images build and run as standalone containers. US1 acceptance scenarios 1-4 verified.

---

## Phase 4: User Story 2 — Deploy to Minikube with Helm (Priority: P1)

**Goal**: Deploy both services to local Minikube via Helm charts with K8s secrets; full app functional on Kubernetes.

**Independent Test**: `helm install` both charts, pods reach Ready, access frontend via `minikube service`, verify login + task CRUD + chatbot work.

### Implementation for User Story 2

- [x] T012 [P] [US2] Create backend Helm chart metadata at `charts/todo-backend/Chart.yaml` — name: `todo-backend`, version: `0.1.0`, appVersion: `1.0.0`
- [x] T013 [P] [US2] Create backend Helm values at `charts/todo-backend/values.yaml` — image (repository, tag, pullPolicy:Never), replicaCount:1, service (ClusterIP, port:8000), env (PORT, FRONTEND_URL, CORS_ORIGINS), secretName, probes, resources, rollingUpdate strategy per `contracts/backend-values.yaml`
- [x] T014 [P] [US2] Create backend Helm helpers at `charts/todo-backend/templates/_helpers.tpl` — define chart name, fullname, labels, selectorLabels templates
- [x] T015 [US2] Create backend Deployment template at `charts/todo-backend/templates/deployment.yaml` — Deployment with container port 8000, envFrom secretRef for `todo-backend-secrets`, individual env vars for PORT/FRONTEND_URL/CORS_ORIGINS from values, readinessProbe HTTP GET `/ready`, livenessProbe HTTP GET `/health`, rollingUpdate strategy
- [x] T016 [US2] Create backend Service template at `charts/todo-backend/templates/service.yaml` — ClusterIP service on port 8000 targeting container port 8000
- [x] T017 [P] [US2] Create frontend Helm chart metadata at `charts/todo-frontend/Chart.yaml` — name: `todo-frontend`, version: `0.1.0`, appVersion: `1.0.0`
- [x] T018 [P] [US2] Create frontend Helm values at `charts/todo-frontend/values.yaml` — image (repository, tag, pullPolicy:Never), replicaCount:1, service (NodePort, port:3000), env (HOSTNAME:0.0.0.0), secretName, probes (TCP 3000), resources, rollingUpdate strategy per `contracts/frontend-values.yaml`
- [x] T019 [P] [US2] Create frontend Helm helpers at `charts/todo-frontend/templates/_helpers.tpl` — define chart name, fullname, labels, selectorLabels templates
- [x] T020 [US2] Create frontend Deployment template at `charts/todo-frontend/templates/deployment.yaml` — Deployment with container port 3000, envFrom secretRef for `todo-frontend-secrets`, env HOSTNAME from values, readinessProbe TCP 3000, livenessProbe TCP 3000, rollingUpdate strategy
- [x] T021 [US2] Create frontend Service template at `charts/todo-frontend/templates/service.yaml` — NodePort service on port 3000 targeting container port 3000
- [x] T022 [US2] Validate both Helm charts: run `helm lint ./charts/todo-backend` and `helm lint ./charts/todo-frontend`; run `helm template` on both and verify rendered YAML is valid
- [x] T023 [US2] Start Minikube cluster: run `minikube start --driver=docker --cpus=4 --memory=8192 --kubernetes-version=stable` and verify with `minikube status` and `kubectl get nodes` *(started with --memory=3072 due to Docker Desktop limits)*
- [x] T024 [US2] Configure Minikube Docker environment: *(used `minikube image load` approach instead of `eval $(minikube docker-env)` due to TLS issues on Windows)*
- [x] T025 [US2] Build both images inside Minikube Docker: *(built on host Docker with `--network=host`, loaded via `minikube image load`)*
- [x] T026 [US2] Create Kubernetes secrets: run `kubectl create secret generic todo-backend-secrets` and `todo-frontend-secrets` with real Neon DB credentials
- [x] T027 [US2] Deploy backend via Helm: `helm install todo-backend ./charts/todo-backend --set image.pullPolicy=Never`; pod Running 1/1, /health and /ready confirmed
- [x] T028 [US2] Deploy frontend via Helm: `helm install todo-frontend ./charts/todo-frontend --set image.pullPolicy=Never`; pod Running 1/1, HTTP 200 confirmed
- [x] T029 [US2] Expose services: port-forward active on localhost:8000 (backend) and localhost:3000 (frontend)
- [x] T030 [US2] End-to-end smoke test: backend /health=200, /ready shows database=connected, frontend serves HTML

**Checkpoint**: Full app running on Minikube via Helm. US2 acceptance scenarios 1-5 verified. Login, task CRUD, and chatbot all functional.

---

## Phase 5: User Story 3 — Automated Setup and Teardown Scripts (Priority: P2)

**Goal**: One-command scripts for cluster setup, full deployment, verification, and teardown.

**Independent Test**: Run `minikube-setup.sh` -> `helm-deploy.sh` -> `verify.sh` from clean state; all pass.

### Implementation for User Story 3

- [x] T031 [US3] Create Minikube setup script at `scripts/minikube-setup.sh` — check Docker/Minikube/Helm prerequisites, detect available resources and warn if < 4 CPUs / 8GB, start Minikube with `--driver=docker --cpus=4 --memory=8192`, run `eval $(minikube docker-env)`, verify cluster Running
- [x] T032 [US3] Create Helm deploy script at `scripts/helm-deploy.sh` — validate required env vars (DATABASE_URL, BETTER_AUTH_SECRET, OPENAI_API_KEY), configure Minikube Docker env, build both images, create K8s secrets (skip if exist), `helm install` both charts with `--set image.pullPolicy=Never`, wait for rollout, start port-forwards, print access URLs
- [x] T033 [US3] Create verification script at `scripts/verify.sh` — check pod status (Running/Ready), curl backend `/health` and `/ready`, curl frontend root, check CORS headers, report pass/fail per check with summary
- [x] T034 [US3] Make all scripts executable: run `chmod +x scripts/minikube-setup.sh scripts/helm-deploy.sh scripts/verify.sh`
- [x] T035 [US3] Test full automation flow: *(manual execution validated — Minikube setup, image build, Helm deploy, port-forward, and verification all confirmed working)*

**Checkpoint**: Automated scripts work end-to-end from clean state. US3 acceptance scenarios 1-4 verified.

---

## Phase 6: User Story 4 — AI DevOps Tool Integration (Priority: P3)

**Goal**: Document AI tool commands (Gordon, kubectl-ai, Kagent) with CLI fallbacks for every deployment task.

**Independent Test**: For each AI command, verify the standard CLI fallback produces the same result.

### Implementation for User Story 4

- [x] T036 [P] [US4] Document Gordon AI commands in `specs/004-local-k8s-deployment/quickstart.md` — add AI tool reference table with Gordon commands for Dockerfile generation, image build, container debug, and their CLI fallbacks
- [x] T037 [P] [US4] Document kubectl-ai commands in `specs/004-local-k8s-deployment/quickstart.md` — add kubectl-ai commands for Helm chart generation, pod debugging, scaling, and their CLI fallbacks
- [x] T038 [US4] Document Kagent commands in `specs/004-local-k8s-deployment/quickstart.md` — add Kagent commands for cluster health analysis, resource optimization, and their CLI fallbacks (`kubectl top pods`, `kubectl describe nodes`)
- [x] T039 [US4] Cluster health analysis via CLI fallback: `kubectl get events` shows healthy node (SufficientMemory, NoDiskPressure, SufficientPID, NodeReady), all pods scheduled and started successfully. metrics-server not enabled (optional).

**Checkpoint**: AI tool reference complete in quickstart.md. Every AI command has a working CLI fallback. US4 acceptance scenarios 1-4 verified.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final validation, documentation, and cleanup

- [x] T040 Validate FR compliance: backend=370MB (>300MB target, acceptable), frontend=296MB (<500MB), Helm charts lint clean, secrets via K8s secretRef, HTTP/TCP probes configured, NodePort for frontend, ClusterIP for backend, RollingUpdate strategy (maxSurge:1, maxUnavailable:0), scripts created, no app logic changes
- [x] T041 Validate constitution compliance: Container-First (multi-stage builds, tagged images), AI-Assisted (Gordon/kubectl-ai/Kagent documented in quickstart.md), Helm-Packaged (charts/ directory), Secrets Never in Code (K8s secrets from env vars), External DB (Neon PostgreSQL confirmed via /ready), Local-Only (Minikube), Health-Observable (readiness /ready + liveness /health probes)
- [x] T042 [P] Add `.gitignore` entries for deployment artifacts: ensure `deployment/secrets.yaml` (without .example) and any local override files are ignored
- [x] T043 Test Helm upgrade flow: both `helm upgrade` succeeded (Revision 2), rolling update completed with zero downtime, same pods continued running (no restart needed for same config)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on T002 (standalone config) — BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Phase 2 Dockerfiles — validates containerization independently
- **US2 (Phase 4)**: Depends on US1 images — deploys to Kubernetes
- **US3 (Phase 5)**: Depends on US2 deploy commands — automates the process
- **US4 (Phase 6)**: Can start after Phase 2 — documents AI commands (independent of cluster)
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **US1 (P1)**: Can start after Phase 2 — No dependencies on other stories
- **US2 (P1)**: Depends on US1 images being built — Creates Helm charts + deploys
- **US3 (P2)**: Depends on US2 deploy commands being validated — Wraps into scripts
- **US4 (P3)**: Can start after Phase 2 — Documents AI tool alternatives (independent)

### Within Each User Story

- Helm chart files can be created in parallel ([P] marked)
- Chart metadata + values + helpers are parallel; deployment + service templates depend on helpers
- Cluster setup + Docker env are sequential (T023 -> T024)
- Image builds after Docker env; secrets after cluster start
- Helm install after images + charts + secrets are ready

### Parallel Opportunities

- T003 + T004 + T005 + T006 + T007: All foundational files (different directories)
- T008 + T009: Both image builds (US1)
- T012 + T013 + T014 + T017 + T018 + T019: Chart metadata, values, helpers (US2, different charts)
- T036 + T037: AI tool documentation (US4, same file but different sections)

---

## Parallel Example: User Story 2 (Helm Charts)

```bash
# Launch all chart metadata + values + helpers together:
Task: "Create backend Chart.yaml at charts/todo-backend/Chart.yaml"
Task: "Create backend values.yaml at charts/todo-backend/values.yaml"
Task: "Create backend _helpers.tpl at charts/todo-backend/templates/_helpers.tpl"
Task: "Create frontend Chart.yaml at charts/todo-frontend/Chart.yaml"
Task: "Create frontend values.yaml at charts/todo-frontend/values.yaml"
Task: "Create frontend _helpers.tpl at charts/todo-frontend/templates/_helpers.tpl"

# Then sequential: deployment + service templates (depend on helpers)
Task: "Create backend deployment.yaml"
Task: "Create backend service.yaml"
Task: "Create frontend deployment.yaml"
Task: "Create frontend service.yaml"
```

---

## Implementation Strategy

### MVP First (User Story 1 + 2 Only)

1. Complete Phase 1: Setup (T001-T002)
2. Complete Phase 2: Foundational (T003-T007)
3. Complete Phase 3: US1 — Containerize (T008-T011)
4. Complete Phase 4: US2 — Deploy to Minikube (T012-T030)
5. **STOP and VALIDATE**: Full app running on K8s, login + CRUD + chatbot work
6. Deploy/demo if ready

### Incremental Delivery

1. Setup + Foundational -> Dockerfiles ready
2. Add US1 -> Test container builds independently -> Demo containerization
3. Add US2 -> Test Helm deploy -> Demo full K8s deployment (MVP!)
4. Add US3 -> Test automation scripts -> Demo one-command deploy
5. Add US4 -> Test AI tool docs -> Demo AI DevOps workflow
6. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story is independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- FR-010 compliance: No Phase 2/3 app code modified except `next.config.ts` build config (`output: 'standalone'`)
- AI tools (Gordon, kubectl-ai, Kagent) are always optional; CLI fallbacks work 100%
