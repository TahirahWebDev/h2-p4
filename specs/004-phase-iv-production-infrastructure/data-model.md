# Data Model: Phase IV Production Infrastructure

## Service Boundaries

### Backend API Service
- **Responsibility**: Handle HTTP requests, business logic, and database operations
- **State Management**: Stateless - all data stored in external database
- **Configuration**: Environment variables for database connection, API keys, etc.

### MCP Server Service
- **Responsibility**: Handle Model Context Protocol communications
- **State Management**: Stateless - all data stored in external database
- **Configuration**: Environment variables for database connection, API keys, etc.

### AI Agent Service
- **Responsibility**: Process AI requests and interact with MCP tools
- **State Management**: Stateless - all data stored in external database
- **Configuration**: Environment variables for database connection, OpenAI API key, etc.

### Frontend Service
- **Responsibility**: Serve static assets and handle client-side interactions
- **State Management**: Stateless - all data stored in browser storage or backend
- **Configuration**: Environment variables for backend API endpoint, etc.

## Kubernetes Resources

### Deployment
- **Purpose**: Manages the desired state of pods
- **Fields**:
  - replicas: Number of pod instances
  - selector: Labels to identify pods
  - template: Pod template specification
  - strategy: Update strategy (RollingUpdate)

### Service
- **Purpose**: Provides network access to a set of pods
- **Fields**:
  - selector: Labels to identify pods
  - ports: Port mappings
  - type: Service type (ClusterIP, NodePort, LoadBalancer)

### ConfigMap
- **Purpose**: Stores non-confidential configuration data
- **Fields**:
  - data: Key-value pairs of configuration data

### Secret
- **Purpose**: Stores confidential data
- **Fields**:
  - data: Base64-encoded confidential data

### Ingress
- **Purpose**: Manages external access to services
- **Fields**:
  - rules: Host and path-based routing rules
  - tls: TLS configuration

### PersistentVolumeClaim
- **Purpose**: Requests storage resources
- **Fields**:
  - accessModes: Access modes (ReadWriteOnce, etc.)
  - resources: Storage requirements

## Environment Variables

### Common Variables
- DATABASE_URL: Database connection string
- ENVIRONMENT: Environment identifier (dev, staging, prod)
- LOG_LEVEL: Logging verbosity level

### Service-Specific Variables
- BACKEND_API_URL: URL of the backend API service
- MCP_SERVER_URL: URL of the MCP server service
- OPENAI_API_KEY: API key for OpenAI services
- FRONTEND_BASE_URL: Base URL for the frontend

## Health Check Endpoints

### Liveness Probe
- **Endpoint**: `/healthz`
- **Response**: 200 OK when service is running

### Readiness Probe
- **Endpoint**: `/ready`
- **Response**: 200 OK when service is ready to receive traffic
- **Checks**: Database connectivity, external service dependencies