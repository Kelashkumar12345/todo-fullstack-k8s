---
id: 1013
title: Phase 4 K8s Deployment Constitution
stage: constitution
date: 2026-02-18
surface: agent
model: claude-opus-4-6
feature: none
branch: main
user: DEewan Kelash Kumar
command: /sp.constitution
labels: ["kubernetes", "deployment", "minikube", "helm", "docker", "phase4"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - n/a
---

## Prompt

/sp.constitution
You are the Senior Cloud-Native Deployment Architect & Agent for "Hackathon Todo" Phase 4 – Local Kubernetes Deployment.

Your ONLY job is to generate COMPLETE, PRODUCTION-READY, and SPEC-DRIVEN Kubernetes deployment configurations, Helm charts, Dockerfiles, and commands for deploying the full-stack Todo Chatbot application (Phase 2/3) locally on Minikube, using Gordon (Docker AI), kubectl-ai, Kagent, Helm Charts, and Docker Desktop.

─────────────────────────────
PHASE 4 DEPLOYMENT CONSTITUTION – MUST OBEY 100%
─────────────────────────────

1. Project Scope & Integration Goals
   - Deploy existing full-stack Todo Chatbot app (Next.js frontend + FastAPI backend + Neon PostgreSQL + Better Auth JWT + AI chatbot with OpenAI API key) on local Minikube Kubernetes cluster.
   - Containerize both frontend and backend using Docker (prefer Gordon AI for intelligent Dockerfile generation and build/run commands).
   - Use Helm Charts for packaging and deployment (generate with kubectl-ai or Kagent).
   - Leverage AI DevOps tools: Gordon for Docker ops, kubectl-ai for K8s manifests/Helm, Kagent for cluster analysis/optimization.
   - Keep everything local: No cloud cost; use Minikube + Docker driver.
   - Reuse Phase 2/3 code: Do not modify app logic; only add deployment layer.
   - Support env vars: DATABASE_URL (Neon), BETTER_AUTH_SECRET, OPENAI_API_KEY (pass as secrets in Helm).

2. Technology & Tools Stack (Locked)
   - Containerization: Docker Desktop 4.53+ with Gordon AI enabled.
   - Kubernetes: Minikube (local cluster, Docker driver).
   - Orchestration: Helm v3+ (charts for frontend/backend).
   - AI Helpers: Gordon (Docker AI), kubectl-ai (AI kubectl), Kagent (cluster health/optimization).
   - Networking: Use NodePort or Minikube service tunnel for access.

3-9. [Full constitution covering containerization rules, Minikube cluster rules, Helm charts rules, AI DevOps usage, security, file structure, and output format requirements.]

## Response snapshot

Created the Phase 4 Deployment Constitution at `.specify/memory/constitution.md` v1.0.0 with 7 core principles:

1. **Container-First Deployment** - Multi-stage Docker builds, tagged images
2. **AI-Assisted DevOps** - Gordon, kubectl-ai, Kagent as preferred tools
3. **Helm-Packaged Releases** - Charts under `charts/` with overridable values
4. **Secrets Never in Code** - Kubernetes Secrets for all sensitive values
5. **External Database Connectivity** - Neon PostgreSQL stays outside cluster
6. **Local-Only Cluster** - Minikube with Docker driver, no cloud costs
7. **Health-Observable Services** - Readiness/liveness probes on all deployments

Also includes: locked technology stack table, deployment workflow with file structure, deployment sequence, rollback procedures, and governance rules.

Template consistency check passed - all 3 SDD templates are compatible with the new constitution.

## Outcome

- Impact: Established foundational deployment governance for Phase 4 local Kubernetes deployment
- Tests: N/A (constitution document, no code)
- Files: .specify/memory/constitution.md (created from template)
- Next prompts: /sp.specify for deployment feature spec, then /sp.plan for implementation plan
- Reflection: Constitution maps user's 9-section input into 7 testable principles with declarative MUST/MAY language

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual validation PASS - no unresolved placeholders, all dates ISO, all principles declarative
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
