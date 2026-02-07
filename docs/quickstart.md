# Quickstart Guide: Phase IV Production Infrastructure

## Overview
This guide explains how to deploy the Evolution of Todo application using Docker and Kubernetes for production-grade infrastructure.

## Prerequisites
- Docker installed locally
- Kubernetes cluster (Minikube, Kind, or cloud-based)
- kubectl configured to connect to the cluster
- Access to container registry (if deploying to remote cluster)

## Building Docker Images

### Backend API
```bash
cd backend
docker build -t todo-backend:latest .
```

### MCP Server
```bash
cd mcp-server  # or wherever MCP server is located
docker build -t todo-mcp-server:latest .
```

### AI Agent Service
```bash
cd ai-agent  # or wherever AI agent is located
docker build -t todo-ai-agent:latest .
```

### Frontend
```bash
cd frontend
docker build -t todo-frontend:latest .
```

## Deploying to Kubernetes

### 1. Apply base manifests
```bash
kubectl apply -f k8s/base/
```

### 2. Apply environment-specific overlays
For development:
```bash
kubectl kustomize k8s/overlays/dev | kubectl apply -f -
```

For staging:
```bash
kubectl kustomize k8s/overlays/staging | kubectl apply -f -
```

For production:
```bash
kubectl kustomize k8s/overlays/prod | kubectl apply -f -
```

### 3. Verify deployment
```bash
kubectl get pods
kubectl get services
kubectl get deployments
```

## Scaling Services

### Horizontal scaling
```bash
kubectl scale deployment backend-deployment --replicas=5
kubectl scale deployment frontend-deployment --replicas=3
```

## Troubleshooting

### Check pod status
```bash
kubectl get pods
kubectl describe pod <pod-name>
```

### Check logs
```bash
kubectl logs -f <pod-name>
```

### Validate deployment
```bash
./scripts/deploy-validate.sh
```

### Validate secrets
```bash
./scripts/validate-secrets.sh
```