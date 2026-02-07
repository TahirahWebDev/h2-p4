#!/bin/bash
# Deployment validation script

echo "Validating deployment..."

# Check if all required Kubernetes resources exist
kubectl get deployments backend-deployment frontend-deployment mcp-server-deployment ai-agent-deployment
if [ $? -ne 0 ]; then
  echo "ERROR: One or more deployments not found"
  exit 1
fi

kubectl get services backend-service frontend-service mcp-server-service ai-agent-service
if [ $? -ne 0 ]; then
  echo "ERROR: One or more services not found"
  exit 1
fi

kubectl get configmap todo-config
if [ $? -ne 0 ]; then
  echo "ERROR: ConfigMap not found"
  exit 1
fi

kubectl get secret todo-secrets
if [ $? -ne 0 ]; then
  echo "ERROR: Secret not found"
  exit 1
fi

echo "All resources validated successfully!"