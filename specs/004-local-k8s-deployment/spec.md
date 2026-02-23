# Feature Specification: Local Kubernetes Deployment

**Feature Branch**: `004-local-k8s-deployment`
**Created**: 2026-02-18
**Status**: Draft
**Input**: User description: "Deploy Phase 2/3 Todo Chatbot app on local Minikube with Docker, Helm, and AI DevOps tools"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Containerize Both Services (Priority: P1)

A developer wants to build Docker images for the Next.js frontend and FastAPI backend so that both services can run as containers, independent of the host machine's runtimes.

**Why this priority**: Containers are the prerequisite for everything else. Without images, nothing deploys to Kubernetes.

**Independent Test**: Build both images locally, run each with `docker run`, and verify the frontend serves on port 3000 and backend responds on port 8000 with `/health` returning `{"status":"healthy"}`.

**Acceptance Scenarios**:

1. **Given** the frontend source code, **When** the frontend Docker image is built, **Then** the image builds successfully under 5 minutes and is under 500MB.
2. **Given** the backend source code, **When** the backend Docker image is built, **Then** the image builds successfully and is under 300MB.
3. **Given** both images are built, **When** the backend container is started with a valid database connection string, **Then** the health endpoint returns HTTP 200 with a healthy status.
4. **Given** the frontend image is built, **When** the frontend container is started, **Then** the application's home page is served successfully.

---

### User Story 2 - Deploy to Minikube with Helm (Priority: P1)

A developer wants to deploy both containerized services to a local Minikube cluster using Helm charts, with secrets injected via Kubernetes Secret objects, so the full app runs on Kubernetes without modifying any application code.

**Why this priority**: This is the core deliverable of Phase 4 -- the app running on Kubernetes.

**Independent Test**: Run Helm install for both charts, wait for pods to become Ready, then access the frontend via Minikube service tunneling and verify login, task CRUD, and chatbot all function.

**Acceptance Scenarios**:

1. **Given** Minikube is running, **When** the backend Helm chart is installed with secrets, **Then** the backend pod reaches Ready state within 90 seconds.
2. **Given** Minikube is running, **When** the frontend Helm chart is installed, **Then** the frontend pod reaches Ready state within 90 seconds.
3. **Given** both services are deployed, **When** the frontend service URL is accessed, **Then** the login page loads in a browser.
4. **Given** the frontend is accessible, **When** a user logs in and creates a task, **Then** the task persists in the external database and appears in the task list.
5. **Given** the frontend is accessible, **When** a user opens the chatbot and sends a task creation message, **Then** the chatbot processes the request via the backend AI endpoint and the task is created.

---

### User Story 3 - Automated Setup and Teardown Scripts (Priority: P2)

A developer wants one-command scripts to start the cluster, build images, deploy charts, and verify health -- and another command to tear everything down -- so onboarding and cleanup are fast.

**Why this priority**: Scripts reduce friction and errors. Important for developer experience but not blocking core deployment.

**Independent Test**: Run the setup script on a clean machine with Docker and Minikube installed, then the deploy script, then the verify script -- all three should complete without errors.

**Acceptance Scenarios**:

1. **Given** Docker Desktop and Minikube are installed, **When** the setup script is run, **Then** a Minikube cluster starts with the Docker driver, 4 CPUs, and 8GB memory.
2. **Given** a running Minikube cluster, **When** the deploy script is run with required secret values, **Then** both Helm releases are installed and pods reach Ready state.
3. **Given** both services are deployed, **When** the verify script is run, **Then** it checks pod status, readiness probes, and service URLs -- reporting pass/fail for each.
4. **Given** a running deployment, **When** the cluster is deleted, **Then** all resources are removed and the cluster is destroyed cleanly.

---

### User Story 4 - AI DevOps Tool Integration (Priority: P3)

A developer wants to use Gordon (Docker AI), kubectl-ai, and Kagent as the preferred tooling for generating Dockerfiles, Helm charts, and cluster diagnostics, with standard CLI fallbacks documented when AI tools are unavailable.

**Why this priority**: AI tool integration is a productivity enhancer. The deployment must work with standard CLI regardless.

**Independent Test**: For each AI tool command documented, verify the equivalent standard CLI command produces the same result.

**Acceptance Scenarios**:

1. **Given** Gordon is available, **When** the AI Dockerfile generation command is run, **Then** an equivalent Dockerfile or build command is generated.
2. **Given** kubectl-ai is available, **When** the AI Helm chart generation command is run, **Then** valid Helm chart files are generated.
3. **Given** Kagent is available, **When** the cluster health analysis command is run after deployment, **Then** a health report is returned with optimization suggestions.
4. **Given** any AI tool is unavailable, **When** the corresponding standard CLI fallback is used, **Then** the same deployment outcome is achieved.

---

### Edge Cases

- What happens when Minikube cannot allocate 4 CPUs / 8GB? The setup script MUST detect insufficient resources and warn the user with minimum requirements.
- What happens when the external database is unreachable from inside the cluster? The backend readiness probe MUST fail, keeping the pod out of service, and logs MUST show the connection error.
- What happens when a secret is missing (e.g., the AI API key not set)? The pod MUST start but the chatbot endpoint MUST return a clear error; task CRUD MUST still work.
- What happens when the frontend cannot reach the backend service? The frontend MUST show a user-friendly connection error, not crash.
- What happens on a Helm upgrade with new image tags? The rollout MUST proceed with zero downtime (rolling update strategy) and be rollbackable.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST containerize the Next.js frontend using a multi-stage Docker build, producing an image under 500MB.
- **FR-002**: System MUST containerize the FastAPI backend using a multi-stage Docker build, producing an image under 300MB.
- **FR-003**: System MUST provide Helm v3 charts for both services with Chart.yaml, values.yaml, and templates containing deployment, service, and secret definitions.
- **FR-004**: System MUST inject sensitive configuration (database URL, auth secret, AI API key) via Kubernetes Secret objects referenced by the Helm chart templates.
- **FR-005**: System MUST deploy to a local Minikube cluster with Docker driver, allocating 4 CPUs and 8GB memory.
- **FR-006**: System MUST configure readiness probes (backend: HTTP GET on readiness endpoint, frontend: TCP port check) and liveness probes on all Deployments.
- **FR-007**: System MUST expose services via NodePort or service tunneling for local browser access.
- **FR-008**: System MUST provide shell scripts for cluster setup, Helm deployment, and deployment verification.
- **FR-009**: System MUST configure cross-origin access on the backend to accept requests from the frontend's cluster service URL.
- **FR-010**: System MUST NOT modify any Phase 2/3 application logic -- only add deployment-layer files.
- **FR-011**: System MUST provide a secrets example file documenting all required secret keys without actual values.
- **FR-012**: System MUST use rolling update strategy in Deployments to support zero-downtime upgrades.

### Key Entities

- **Docker Image**: Immutable build artifact for a service (frontend or backend), tagged with version, containing all runtime dependencies.
- **Helm Chart**: Packaged Kubernetes resource definitions (Deployment, Service, Secret) with configurable values for environment-specific overrides.
- **Kubernetes Secret**: Encoded sensitive configuration (database URL, auth secret, API key) mounted as environment variables in pods.
- **Minikube Cluster**: Local single-node Kubernetes cluster running via Docker driver, providing the deployment target.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A developer with Docker Desktop and Minikube installed can deploy the full application in under 10 minutes using provided scripts.
- **SC-002**: After deployment, all application features (login, task CRUD, chatbot) function identically to the hosted version.
- **SC-003**: Both pods reach Ready state within 90 seconds of Helm install.
- **SC-004**: Frontend Docker image is under 500MB; backend Docker image is under 300MB.
- **SC-005**: Cluster teardown cleans up all resources in under 30 seconds.
- **SC-006**: Helm upgrade with new image tags completes a rolling update without dropping active user connections.
- **SC-007**: Every deployment command has both an AI-tool version and a standard CLI fallback documented.

## Assumptions

- Docker Desktop 4.53+ is installed and running with at least 4 CPUs and 8GB memory allocated.
- Minikube is installed on the developer's machine.
- Helm v3 is installed on the developer's machine.
- The external PostgreSQL database (Neon) is accessible from the developer's network.
- The developer has valid values for all required secrets (database URL, auth secret, AI API key).
- AI DevOps tools (Gordon, kubectl-ai, Kagent) may or may not be installed; standard CLI always works as fallback.
- The backend defaults to port 7860 in its source code but Kubernetes deployment will override PORT to 8000.
- The frontend uses an environment variable to locate the backend; this must be set to the backend's Kubernetes service URL.
