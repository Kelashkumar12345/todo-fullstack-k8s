# Research: Local Kubernetes Deployment

**Feature**: 004-local-k8s-deployment
**Date**: 2026-02-18

## R1: Next.js Docker Deployment Strategy

**Decision**: Multi-stage build with standalone output mode

**Rationale**: Next.js `output: 'standalone'` produces a minimal `server.js` that includes only the necessary node_modules. This reduces image size from ~1GB (full node_modules) to ~200-400MB. The standalone server handles both SSR and static file serving.

**Alternatives considered**:
- Full node_modules copy: Larger image (~1GB+), slow builds, unnecessary dependencies
- Nginx serving static export: Loses SSR/API routes (Better Auth server-side auth would break)
- Custom Node server: Extra complexity, no benefit over standalone

**Source**: Next.js documentation on standalone output; Vercel Docker examples

## R2: Minikube Docker Environment for Local Images

**Decision**: Use `eval $(minikube docker-env)` + `imagePullPolicy: Never`

**Rationale**: Minikube runs its own Docker daemon inside the VM/container. By pointing the host's Docker CLI to Minikube's daemon, images built locally are directly available to Kubernetes without needing a registry (Docker Hub, local registry). Setting `imagePullPolicy: Never` ensures K8s uses the local image.

**Alternatives considered**:
- Local Docker registry (registry:2): Extra infrastructure to manage; overkill for local dev
- `minikube image load`: Works but slower (copies image into Minikube); `docker-env` is faster
- `minikube image build`: Uses Minikube's builder but less flexible than direct Docker

**Source**: Minikube handbook on local images

## R3: Secret Management for Helm Charts

**Decision**: Pre-create secrets via `kubectl create secret`, reference via `secretKeyRef` in Helm templates

**Rationale**: Separates secret lifecycle from Helm release lifecycle. Secrets are not stored in Helm release metadata (visible via `helm get values`). The Helm chart templates reference the secret by name using `envFrom.secretRef` or individual `env.valueFrom.secretKeyRef`.

**Alternatives considered**:
- Helm `--set` for secret values: Values visible in Helm release history
- Helm-managed Secret template with values: Secrets in Helm metadata; risk of `helm get values` leaking
- External Secrets Operator: Overkill for local development
- Sealed Secrets: Requires controller installation; overkill locally

## R4: Frontend Server-Side Auth Requires Database Access

**Decision**: Frontend container needs DATABASE_URL and BETTER_AUTH_SECRET environment variables

**Rationale**: Analysis of `frontend/lib/auth.ts` shows Better Auth creates a direct `pg.Pool` connection to the database. The `frontend/app/api/session-token/route.ts` calls `auth.api.getSession()` which queries the database, then signs a JWT using BETTER_AUTH_SECRET. These are server-side operations in Next.js and execute inside the container.

**Impact**: The frontend Helm chart must mount these secrets as environment variables, same as the backend.

## R5: Backend PORT Configuration

**Decision**: Override PORT to 8000 via Kubernetes environment variable

**Rationale**: The backend `main.py` defaults to `PORT=7860` (Hugging Face Spaces convention). In Kubernetes, we standardize on port 8000 to match the spec and frontend's default `NEXT_PUBLIC_API_URL=http://localhost:8000`. The PORT env var is already read from environment in the code.

## R6: CORS Configuration for Kubernetes

**Decision**: Set FRONTEND_URL and CORS_ORIGINS env vars on the backend to match frontend's access URLs

**Rationale**: The backend reads `FRONTEND_URL` (single origin) and `CORS_ORIGINS` (comma-separated additional origins) from environment. In Kubernetes, the frontend is accessed from the host browser via `minikube service` URL or `localhost:3000` (port-forward). Both must be in the allowed origins list. The backend already supports this via env vars -- no code changes needed.

## R7: AI DevOps Tools Availability

**Decision**: Document all AI tool commands with CLI fallbacks; never block on AI tool availability

**Rationale**: Gordon (Docker AI) requires Docker Desktop beta features enabled. kubectl-ai requires a separate installation and API key. Kagent requires cluster-level installation. None of these are guaranteed to be available. The plan must work 100% with standard CLI.

**Gordon availability**: Docker Desktop > Settings > Beta features > Docker AI (may require Docker Pro subscription)
**kubectl-ai**: Installed via `brew install kubectl-ai` or binary download; requires OpenAI API key
**Kagent**: Installed as a Kubernetes operator; requires Helm chart installation into cluster
