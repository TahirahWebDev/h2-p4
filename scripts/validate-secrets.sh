#!/bin/bash
# Secrets validation script

echo "Validating secrets..."

# Check if the secrets exist in Kubernetes
kubectl get secret todo-secrets
if [ $? -ne 0 ]; then
  echo "ERROR: Secret 'todo-secrets' not found"
  exit 1
fi

echo "Secrets validated successfully!"