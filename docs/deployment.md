# Deployment Guide

## Overview

This guide covers the deployment of the Healthcare Provider Data Validation system across different environments, from local development to production.

## Prerequisites

### System Requirements
- **CPU**: 4+ cores recommended (8+ for production)
- **Memory**: 8GB minimum (16GB+ for production)
- **Storage**: 100GB minimum (500GB+ for production)
- **Network**: Stable internet connection for external API calls

### Software Dependencies
- Docker 20.10+
- Docker Compose 2.0+
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+

## Environment Setup

### Development Environment

#### 1. Clone Repository
```bash
git clone <repository-url>
cd ey-techathon
```

#### 2. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit environment variables
nano .env
```

**Required Environment Variables:**
```env
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/provider_validation
REDIS_URL=redis://localhost:6379/0

# API Keys
OPENAI_API_KEY=your_openai_api_key
GOOGLE_MAPS_API_KEY=your_google_maps_api_key

# Security
SECRET_KEY=your_super_secret_key_here
ALGORITHM=HS256

# Application
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO
```

#### 3. Start Development Services
```bash
# Using Docker Compose (Recommended)
docker-compose up -d

# Or manually start services
# Start PostgreSQL
docker run -d --name postgres \
  -e POSTGRES_DB=provider_validation \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  postgres:15

# Start Redis
docker run -d --name redis -p 6379:6379 redis:7

# Install Python dependencies
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run database migrations
python -m src.core.database.migrate

# Start API server
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# Start Celery worker (new terminal)
celery -A src.core.celery worker --loglevel=info

# Start frontend (new terminal)
cd frontend
npm install
npm start
```

#### 4. Verify Installation
```bash
# Check API health
curl http://localhost:8000/health

# Check frontend
curl http://localhost:3000
```

### Staging Environment

#### 1. Infrastructure Setup
```bash
# Create staging namespace
kubectl create namespace provider-validation-staging

# Create configmap for environment variables
kubectl create configmap app-config \
  --from-env-file=.env.staging \
  -n provider-validation-staging
```

#### 2. Database Setup
```bash
# Deploy PostgreSQL with persistence
kubectl apply -f k8s/staging/postgres.yaml

# Run database migrations
kubectl run migrate --rm -i --image=provider-validation:latest \
  --command -- python -m src.core.database.migrate \
  -n provider-validation-staging
```

#### 3. Application Deployment
```bash
# Deploy Redis
kubectl apply -f k8s/staging/redis.yaml

# Deploy API service
kubectl apply -f k8s/staging/api.yaml

# Deploy Celery workers
kubectl apply -f k8s/staging/workers.yaml

# Deploy frontend
kubectl apply -f k8s/staging/frontend.yaml

# Create ingress
kubectl apply -f k8s/staging/ingress.yaml
```

### Production Environment

#### 1. Infrastructure Requirements

**Cloud Resources (AWS Example):**
```yaml
# terraform/production/main.tf
resource "aws_eks_cluster" "main" {
  name     = "provider-validation-prod"
  role_arn = aws_iam_role.cluster.arn
  version  = "1.28"

  vpc_config {
    subnet_ids = [
      aws_subnet.private_1.id,
      aws_subnet.private_2.id,
      aws_subnet.public_1.id,
      aws_subnet.public_2.id,
    ]
  }
}

resource "aws_rds_cluster" "postgres" {
  cluster_identifier      = "provider-validation-db"
  engine                 = "aurora-postgresql"
  engine_version         = "15.4"
  database_name          = "provider_validation"
  master_username        = "postgres"
  manage_master_user_password = true

  backup_retention_period = 30
  backup_window          = "03:00-04:00"
  maintenance_window     = "sun:04:00-sun:05:00"

  vpc_security_group_ids = [aws_security_group.rds.id]
  db_subnet_group_name   = aws_db_subnet_group.main.name

  storage_encrypted = true
  kms_key_id       = aws_kms_key.rds.arn
}

resource "aws_elasticache_replication_group" "redis" {
  replication_group_id       = "provider-validation-redis"
  description                = "Redis cluster for provider validation"

  node_type                  = "cache.r6g.large"
  port                       = 6379
  parameter_group_name       = "default.redis7"

  num_cache_clusters         = 2
  automatic_failover_enabled = true
  multi_az_enabled          = true

  subnet_group_name = aws_elasticache_subnet_group.main.name
  security_group_ids = [aws_security_group.redis.id]

  at_rest_encryption_enabled = true
  transit_encryption_enabled = true
}
```

#### 2. Kubernetes Deployment

**Namespace and Secrets:**
```yaml
# k8s/production/namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: provider-validation-prod

---
# k8s/production/secrets.yaml
apiVersion: v1
kind: Secret
metadata:
  name: app-secrets
  namespace: provider-validation-prod
type: Opaque
data:
  DATABASE_URL: <base64-encoded-database-url>
  OPENAI_API_KEY: <base64-encoded-openai-key>
  GOOGLE_MAPS_API_KEY: <base64-encoded-google-maps-key>
  SECRET_KEY: <base64-encoded-secret-key>
```

**API Service:**
```yaml
# k8s/production/api.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
  namespace: provider-validation-prod
spec:
  replicas: 3
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
      - name: api
        image: provider-validation:v1.0.0
        ports:
        - containerPort: 8000
        env:
        - name: ENVIRONMENT
          value: "production"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: DATABASE_URL
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5

---
apiVersion: v1
kind: Service
metadata:
  name: api-service
  namespace: provider-validation-prod
spec:
  selector:
    app: api
  ports:
  - port: 80
    targetPort: 8000
  type: ClusterIP
```

**Celery Workers:**
```yaml
# k8s/production/workers.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: celery-workers
  namespace: provider-validation-prod
spec:
  replicas: 5
  selector:
    matchLabels:
      app: celery-worker
  template:
    metadata:
      labels:
        app: celery-worker
    spec:
      containers:
      - name: worker
        image: provider-validation:v1.0.0
        command: ["celery", "-A", "src.core.celery", "worker", "--loglevel=info"]
        env:
        - name: ENVIRONMENT
          value: "production"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: DATABASE_URL
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
```

#### 3. Load Balancer Configuration

**Application Load Balancer (AWS):**
```yaml
# k8s/production/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: main-ingress
  namespace: provider-validation-prod
  annotations:
    alb.ingress.kubernetes.io/scheme: internet-facing
    alb.ingress.kubernetes.io/target-type: ip
    alb.ingress.kubernetes.io/certificate-arn: arn:aws:acm:region:account:certificate/cert-id
    alb.ingress.kubernetes.io/ssl-redirect: "443"
spec:
  ingressClassName: alb
  rules:
  - host: api.provider-validation.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: api-service
            port:
              number: 80
  - host: app.provider-validation.com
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

#### 4. Monitoring Setup

**Prometheus Configuration:**
```yaml
# k8s/production/monitoring.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: prometheus
  namespace: provider-validation-prod
spec:
  replicas: 1
  selector:
    matchLabels:
      app: prometheus
  template:
    metadata:
      labels:
        app: prometheus
    spec:
      containers:
      - name: prometheus
        image: prom/prometheus:latest
        ports:
        - containerPort: 9090
        volumeMounts:
        - name: config
          mountPath: /etc/prometheus
        resources:
          requests:
            memory: "2Gi"
            cpu: "500m"
          limits:
            memory: "4Gi"
            cpu: "1000m"
      volumes:
      - name: config
        configMap:
          name: prometheus-config
```

## Deployment Strategies

### Blue-Green Deployment

#### 1. Prepare Green Environment
```bash
# Create green namespace
kubectl create namespace provider-validation-green

# Deploy new version to green environment
kubectl apply -f k8s/production/ -n provider-validation-green

# Wait for green environment to be healthy
kubectl wait --for=condition=ready pod -l app=api -n provider-validation-green --timeout=300s
```

#### 2. Run Smoke Tests
```bash
# Test green environment
./scripts/smoke-tests.sh provider-validation-green

# Load test
./scripts/load-test.sh provider-validation-green
```

#### 3. Switch Traffic
```bash
# Update ingress to point to green environment
kubectl patch ingress main-ingress -p '{"spec":{"rules":[...]}}' -n provider-validation-green

# Monitor metrics and logs
kubectl logs -f deployment/api -n provider-validation-green
```

#### 4. Cleanup Blue Environment
```bash
# After successful deployment, cleanup old environment
kubectl delete namespace provider-validation-prod

# Rename green to production
kubectl patch namespace provider-validation-green --type='merge' -p='{"metadata":{"name":"provider-validation-prod"}}'
```

### Rolling Updates

```yaml
# Deployment with rolling update strategy
spec:
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
```

```bash
# Perform rolling update
kubectl set image deployment/api api=provider-validation:v1.1.0 -n provider-validation-prod

# Monitor rollout
kubectl rollout status deployment/api -n provider-validation-prod

# Rollback if needed
kubectl rollout undo deployment/api -n provider-validation-prod
```

## Database Migrations

### Development Migrations
```bash
# Create new migration
alembic revision --autogenerate -m "Add new provider fields"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Production Migrations
```bash
# Backup database before migration
pg_dump -h prod-db-host -U postgres provider_validation > backup_$(date +%Y%m%d_%H%M%S).sql

# Apply migrations with downtime
kubectl scale deployment api --replicas=0 -n provider-validation-prod
kubectl run migrate --rm -i --image=provider-validation:latest \
  --command -- python -m alembic upgrade head \
  -n provider-validation-prod
kubectl scale deployment api --replicas=3 -n provider-validation-prod

# Zero-downtime migrations (when possible)
# 1. Deploy compatible schema changes first
# 2. Deploy application changes
# 3. Remove deprecated schema elements
```

## Monitoring and Alerting

### Health Checks
```bash
# API health check
curl -f https://api.provider-validation.com/health || exit 1

# Database connectivity
curl -f https://api.provider-validation.com/health/db || exit 1

# Queue status
curl -f https://api.provider-validation.com/health/queue || exit 1
```

### Prometheus Alerts
```yaml
# prometheus/alerts.yaml
groups:
- name: provider-validation
  rules:
  - alert: HighErrorRate
    expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
    for: 2m
    labels:
      severity: critical
    annotations:
      summary: High error rate detected

  - alert: QueueBacklog
    expr: celery_queue_length > 1000
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: Celery queue backlog detected
```

## Security Considerations

### SSL/TLS Configuration
```yaml
# Use cert-manager for automatic SSL certificate management
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: admin@provider-validation.com
    privateKeySecretRef:
      name: letsencrypt-prod
    solvers:
    - http01:
        ingress:
          class: alb
```

### Network Policies
```yaml
# Restrict network access
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: api-network-policy
  namespace: provider-validation-prod
spec:
  podSelector:
    matchLabels:
      app: api
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: ingress-nginx
    ports:
    - protocol: TCP
      port: 8000
  egress:
  - to: []
    ports:
    - protocol: TCP
      port: 5432  # PostgreSQL
    - protocol: TCP
      port: 6379  # Redis
    - protocol: TCP
      port: 443   # HTTPS
```

### Secret Management
```bash
# Use external secret management
kubectl apply -f - <<EOF
apiVersion: external-secrets.io/v1beta1
kind: SecretStore
metadata:
  name: aws-secret-store
  namespace: provider-validation-prod
spec:
  provider:
    aws:
      service: SecretsManager
      region: us-west-2
      auth:
        jwt:
          serviceAccountRef:
            name: external-secrets-sa
EOF
```

## Backup and Recovery

### Database Backups
```bash
# Automated backup script
#!/bin/bash
BACKUP_DIR="/backups/provider_validation"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup
pg_dump -h $DB_HOST -U $DB_USER -d provider_validation \
  --format=custom \
  --compress=9 \
  --file="$BACKUP_DIR/backup_$DATE.dump"

# Upload to S3
aws s3 cp "$BACKUP_DIR/backup_$DATE.dump" \
  s3://provider-validation-backups/database/

# Cleanup old backups (keep 30 days)
find $BACKUP_DIR -name "backup_*.dump" -mtime +30 -delete
```

### Application Data Backup
```bash
# Backup Redis data
redis-cli --rdb backup_$(date +%Y%m%d_%H%M%S).rdb

# Backup file uploads
tar -czf uploads_backup_$(date +%Y%m%d_%H%M%S).tar.gz /app/uploads/
```

### Disaster Recovery
```bash
# Database recovery
pg_restore -h $DB_HOST -U $DB_USER -d provider_validation \
  --clean --if-exists backup_20240115_120000.dump

# Redis recovery
redis-cli --pipe < backup_20240115_120000.rdb

# Application deployment from backup
kubectl apply -f k8s/production/
kubectl wait --for=condition=ready pod -l app=api --timeout=300s
```

## Performance Tuning

### Database Optimization
```sql
-- Index optimization
CREATE INDEX CONCURRENTLY idx_providers_npi ON providers(npi);
CREATE INDEX CONCURRENTLY idx_providers_state ON providers(state);
CREATE INDEX CONCURRENTLY idx_validation_results_provider_id ON validation_results(provider_id);

-- Connection pooling
ALTER SYSTEM SET max_connections = 200;
ALTER SYSTEM SET shared_buffers = '4GB';
ALTER SYSTEM SET effective_cache_size = '12GB';
```

### Application Optimization
```yaml
# Resource limits and requests
resources:
  requests:
    memory: "1Gi"
    cpu: "500m"
  limits:
    memory: "2Gi"
    cpu: "1000m"

# Horizontal Pod Autoscaler
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

## Troubleshooting

### Common Issues

#### 1. Database Connection Issues
```bash
# Check database connectivity
kubectl exec -it api-pod -- python -c "
import psycopg2
conn = psycopg2.connect('$DATABASE_URL')
print('Database connection successful')
"

# Check connection pool status
kubectl logs deployment/api | grep "connection pool"
```

#### 2. Celery Worker Issues
```bash
# Check worker status
kubectl exec -it celery-worker-pod -- celery -A src.core.celery status

# Monitor task queue
kubectl exec -it celery-worker-pod -- celery -A src.core.celery monitor

# Restart workers
kubectl rollout restart deployment/celery-workers
```

#### 3. External API Rate Limits
```bash
# Check API usage
kubectl logs deployment/api | grep "rate.limit"

# Implement backoff strategy
kubectl patch configmap app-config -p '{"data":{"REQUEST_DELAY":"2.0"}}'
```

### Log Analysis
```bash
# Centralized logging with ELK stack
kubectl logs -f deployment/api | grep ERROR

# Structured log query
kubectl logs deployment/api --since=1h | jq '.level == "ERROR"'

# Performance monitoring
kubectl top pods -n provider-validation-prod
kubectl top nodes
```

This deployment guide provides a comprehensive approach to deploying the Healthcare Provider Validation system across different environments with proper monitoring, security, and disaster recovery considerations.