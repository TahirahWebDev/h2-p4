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

## Preparing Kubernetes Manifests

### 1. Namespace (optional but recommended)
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: todo-app
```

### 2. ConfigMaps and Secrets
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: todo-config
  namespace: todo-app
data:
  DATABASE_URL: "postgresql://user:password@db-host:5432/todo_db"
  ENVIRONMENT: "development"
  LOG_LEVEL: "info"
---
apiVersion: v1
kind: Secret
metadata:
  name: todo-secrets
  namespace: todo-app
type: Opaque
data:
  OPENAI_API_KEY: <base64-encoded-api-key>
```

### 3. Deployments
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend-deployment
  namespace: todo-app
spec:
  replicas: 2
  selector:
    matchLabels:
      app: todo-backend
  template:
    metadata:
      labels:
        app: todo-backend
    spec:
      containers:
      - name: backend
        image: todo-backend:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: todo-config
        - secretRef:
            name: todo-secrets
        livenessProbe:
          httpGet:
            path: /healthz
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

Similar deployments for MCP server, AI agent, and frontend services.

### 4. Services
```yaml
apiVersion: v1
kind: Service
metadata:
  name: backend-service
  namespace: todo-app
spec:
  selector:
    app: todo-backend
  ports:
    - protocol: TCP
      port: 80
      targetPort: 8000
  type: ClusterIP
```

### 5. Ingress (optional)
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: todo-ingress
  namespace: todo-app
spec:
  rules:
  - host: todo.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: frontend-service
            port:
              number: 80
```

## Deploying to Kubernetes

### 1. Apply all manifests
```bash
kubectl apply -f namespace.yaml
kubectl apply -f configmaps-secrets.yaml
kubectl apply -f deployments.yaml
kubectl apply -f services.yaml
kubectl apply -f ingress.yaml  # if using ingress
```

### 2. Verify deployment
```bash
kubectl get pods -n todo-app
kubectl get services -n todo-app
kubectl get deployments -n todo-app
```

### 3. Check logs
```bash
kubectl logs -l app=todo-backend -n todo-app
kubectl logs -l app=todo-frontend -n todo-app
```

## Scaling Services

### Horizontal scaling
```bash
kubectl scale deployment backend-deployment --replicas=5 -n todo-app
kubectl scale deployment frontend-deployment --replicas=3 -n todo-app
```

### Auto-scaling with HPA
```bash
kubectl autoscale deployment backend-deployment --cpu-percent=50 --min=2 --max=10 -n todo-app
```

## Updating Services

### Rolling updates
```bash
# Build new image
docker build -t todo-backend:v2.0 .

# Push to registry (if needed)
docker push todo-backend:v2.0

# Update deployment
kubectl set image deployment/backend-deployment backend=todo-backend:v2.0 -n todo-app
```

## Troubleshooting

### Check pod status
```bash
kubectl get pods -n todo-app
kubectl describe pod <pod-name> -n todo-app
```

### Check service connectivity
```bash
kubectl exec -it <pod-name> -n todo-app -- nslookup backend-service.todo-app.svc.cluster.local
```

### View logs
```bash
kubectl logs -f <pod-name> -n todo-app
```

## Cleanup

### Delete all resources
```bash
kubectl delete namespace todo-app
```