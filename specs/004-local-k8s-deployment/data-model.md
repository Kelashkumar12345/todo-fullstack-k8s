# Data Model: Local Kubernetes Deployment

**Feature**: 004-local-k8s-deployment
**Date**: 2026-02-18

## Overview

Phase 4 introduces no new database entities. The data model describes the Kubernetes deployment artifacts and their relationships.

## Deployment Entities

### Docker Image

| Attribute | Description |
|-----------|-------------|
| name | Image name (`todo-frontend` or `todo-backend`) |
| tag | Version tag (default: `latest`) |
| build_context | Source directory (`./frontend` or `./backend`) |
| dockerfile_path | Path to Dockerfile (`docker/frontend/Dockerfile` or `docker/backend/Dockerfile`) |
| max_size | Size constraint (500MB frontend, 300MB backend) |
| pull_policy | `Never` (local images only) |

### Helm Chart

| Attribute | Description |
|-----------|-------------|
| name | Chart name (`todo-frontend` or `todo-backend`) |
| version | Chart version (starts at `0.1.0`) |
| app_version | Application version (`1.0.0`) |
| values | Configurable parameters (image, replicas, env, probes, resources) |
| templates | Kubernetes resource templates (deployment, service, secret) |

### Kubernetes Secret

| Attribute | Description |
|-----------|-------------|
| name | Secret name (`todo-backend-secrets` or `todo-frontend-secrets`) |
| type | `Opaque` |
| keys | Set of secret key names |

**Backend secrets**: DATABASE_URL, BETTER_AUTH_SECRET, OPENAI_API_KEY
**Frontend secrets**: DATABASE_URL, BETTER_AUTH_SECRET

### Kubernetes Deployment

| Attribute | Description |
|-----------|-------------|
| name | Deployment name (matches chart name) |
| replicas | Number of pod replicas (default: 1) |
| image | Docker image reference |
| ports | Container ports (3000 frontend, 8000 backend) |
| env_from | Secret reference for environment variables |
| readiness_probe | Health check for traffic routing |
| liveness_probe | Health check for restart decisions |
| strategy | RollingUpdate (maxSurge=1, maxUnavailable=0) |

### Kubernetes Service

| Attribute | Description |
|-----------|-------------|
| name | Service name (matches chart name) |
| type | NodePort (frontend) or ClusterIP (backend) |
| port | Service port (3000 or 8000) |
| target_port | Container port (3000 or 8000) |

## Entity Relationships

```
Docker Image ──builds-into──> Kubernetes Deployment
Helm Chart ──defines──> Kubernetes Deployment
Helm Chart ──defines──> Kubernetes Service
Helm Chart ──references──> Kubernetes Secret
Kubernetes Secret ──injects-env──> Kubernetes Deployment
Kubernetes Service ──routes-to──> Kubernetes Deployment
Frontend Service ──calls-api──> Backend Service
Backend Deployment ──connects-to──> External Neon DB
Frontend Deployment ──connects-to──> External Neon DB (via Better Auth)
```

## Environment Variable Map

| Variable | Backend | Frontend | Source | Purpose |
|----------|---------|----------|--------|---------|
| DATABASE_URL | Yes | Yes | Secret | Neon PostgreSQL connection |
| BETTER_AUTH_SECRET | Yes | Yes | Secret | JWT signing/verification |
| OPENAI_API_KEY | Yes | No | Secret | AI chatbot API access |
| PORT | Yes (8000) | No | values.yaml | Backend listen port |
| FRONTEND_URL | Yes | No | values.yaml | CORS origin allowlist |
| CORS_ORIGINS | Yes | No | values.yaml | Additional CORS origins |
| NEXT_PUBLIC_API_URL | No | Yes (build-time) | Baked at build | Backend URL for browser API calls |
| HOSTNAME | No | Yes (0.0.0.0) | values.yaml | Next.js listen address |
