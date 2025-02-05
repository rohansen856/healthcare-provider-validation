# Technical Architecture

## System Overview

The Healthcare Provider Data Validation and Directory Management system follows a microservices architecture with AI agents orchestrated through a central API. The system is designed for scalability, reliability, and maintainability.

## High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        WEB[Web Dashboard]
        API_CLIENT[API Clients]
        MOBILE[Mobile App]
    end

    subgraph "API Gateway"
        GATEWAY[FastAPI Gateway]
        AUTH[Authentication]
        RATE_LIMIT[Rate Limiting]
    end

    subgraph "Core Services"
        ORCHESTRATOR[Agent Orchestrator]
        VALIDATOR[Data Validation Service]
        ENRICHER[Information Enrichment Service]
        QA[Quality Assurance Service]
        MANAGER[Directory Management Service]
    end

    subgraph "AI Agent Layer"
        AGENT_VAL[Validation Agent]
        AGENT_ENR[Enrichment Agent]
        AGENT_QA[QA Agent]
        AGENT_MGR[Management Agent]
    end

    subgraph "Data Layer"
        POSTGRES[(PostgreSQL)]
        REDIS[(Redis Cache)]
        FILES[File Storage]
    end

    subgraph "External Services"
        NPI[NPI Registry API]
        GOOGLE[Google Maps API]
        OPENAI[OpenAI API]
        SCRAPED[Web Sources]
    end

    subgraph "Infrastructure"
        CELERY[Celery Workers]
        PROMETHEUS[Prometheus]
        GRAFANA[Grafana]
    end

    WEB --> GATEWAY
    API_CLIENT --> GATEWAY
    MOBILE --> GATEWAY

    GATEWAY --> ORCHESTRATOR
    ORCHESTRATOR --> VALIDATOR
    ORCHESTRATOR --> ENRICHER
    ORCHESTRATOR --> QA
    ORCHESTRATOR --> MANAGER

    VALIDATOR --> AGENT_VAL
    ENRICHER --> AGENT_ENR
    QA --> AGENT_QA
    MANAGER --> AGENT_MGR

    AGENT_VAL --> NPI
    AGENT_VAL --> GOOGLE
    AGENT_VAL --> SCRAPED
    AGENT_ENR --> OPENAI
    AGENT_ENR --> SCRAPED

    ORCHESTRATOR --> POSTGRES
    ORCHESTRATOR --> REDIS
    CELERY --> POSTGRES
    CELERY --> REDIS

    PROMETHEUS --> GRAFANA
```

## Component Architecture

### 1. API Layer

#### FastAPI Gateway
- **Purpose**: Central entry point for all client requests
- **Responsibilities**:
  - Request routing and validation
  - Authentication and authorization
  - Rate limiting and throttling
  - Response formatting and error handling
  - API documentation generation

#### Authentication Service
- **Technology**: JWT with passlib
- **Features**:
  - Token-based authentication
  - Role-based access control (RBAC)
  - Session management
  - API key management for external integrations

### 2. Core Services Layer

#### Agent Orchestrator
- **Purpose**: Coordinates AI agent execution and workflow management
- **Responsibilities**:
  - Workflow state management
  - Agent task distribution
  - Result aggregation
  - Error handling and retry logic
  - Performance monitoring

#### Data Validation Service
- **Purpose**: Manages provider data validation workflows
- **Components**:
  - NPI Registry integration
  - Phone/address validation
  - Web scraping coordination
  - Confidence score calculation

#### Information Enrichment Service
- **Purpose**: Enhances provider data from multiple sources
- **Components**:
  - Public source mining
  - Professional profile analysis
  - Geographic analysis
  - Data standardization

#### Quality Assurance Service
- **Purpose**: Ensures data quality and identifies anomalies
- **Components**:
  - Multi-source comparison
  - Fraud detection algorithms
  - Quality metrics calculation
  - Manual review prioritization

#### Directory Management Service
- **Purpose**: Manages provider directory updates and reporting
- **Components**:
  - Directory entry generation
  - Alert management
  - Report generation
  - Workflow queue management

### 3. AI Agent Layer

#### Validation Agent
```python
class ValidationAgent:
    def __init__(self):
        self.npi_client = NPIRegistryClient()
        self.phone_validator = PhoneValidator()
        self.address_validator = AddressValidator()
        self.web_scraper = WebScraper()

    async def validate_provider(self, provider_data):
        # Multi-source validation logic
        pass
```

#### Enrichment Agent
```python
class EnrichmentAgent:
    def __init__(self):
        self.openai_client = OpenAIClient()
        self.web_analyzer = WebsiteAnalyzer()
        self.profile_extractor = ProfileExtractor()

    async def enrich_provider_data(self, provider_data):
        # Data enrichment logic
        pass
```

#### Quality Assurance Agent
```python
class QualityAssuranceAgent:
    def __init__(self):
        self.comparator = DataComparator()
        self.fraud_detector = FraudDetector()
        self.metrics_calculator = MetricsCalculator()

    async def assess_quality(self, validation_results):
        # Quality assessment logic
        pass
```

#### Directory Management Agent
```python
class DirectoryManagementAgent:
    def __init__(self):
        self.report_generator = ReportGenerator()
        self.alert_manager = AlertManager()
        self.queue_manager = QueueManager()

    async def manage_directory(self, provider_data):
        # Directory management logic
        pass
```

### 4. Data Layer

#### Database Schema (PostgreSQL)

```sql
-- Provider table
CREATE TABLE providers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    npi VARCHAR(10) UNIQUE,
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    organization_name VARCHAR(500),
    phone VARCHAR(20),
    email VARCHAR(255),
    address_line1 VARCHAR(500),
    address_line2 VARCHAR(500),
    city VARCHAR(255),
    state VARCHAR(2),
    zip_code VARCHAR(10),
    specialties JSONB,
    licenses JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Validation results table
CREATE TABLE validation_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider_id UUID REFERENCES providers(id),
    validation_type VARCHAR(50),
    status VARCHAR(20),
    confidence_score DECIMAL(3,2),
    validation_data JSONB,
    validated_at TIMESTAMP DEFAULT NOW()
);

-- Quality metrics table
CREATE TABLE quality_metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider_id UUID REFERENCES providers(id),
    accuracy_score DECIMAL(3,2),
    completeness_score DECIMAL(3,2),
    consistency_score DECIMAL(3,2),
    freshness_score DECIMAL(3,2),
    overall_score DECIMAL(3,2),
    calculated_at TIMESTAMP DEFAULT NOW()
);

-- Validation workflows table
CREATE TABLE validation_workflows (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255),
    status VARCHAR(20),
    total_providers INTEGER,
    validated_providers INTEGER,
    avg_confidence_score DECIMAL(3,2),
    started_at TIMESTAMP,
    completed_at TIMESTAMP
);
```

#### Caching Strategy (Redis)

```python
# Cache keys structure
CACHE_KEYS = {
    'provider_data': 'provider:{provider_id}',
    'npi_lookup': 'npi:{npi_number}',
    'validation_results': 'validation:{provider_id}:{validation_type}',
    'quality_scores': 'quality:{provider_id}',
    'workflow_status': 'workflow:{workflow_id}'
}

# Cache TTL settings
CACHE_TTL = {
    'provider_data': 3600,  # 1 hour
    'npi_lookup': 86400,    # 24 hours
    'validation_results': 1800,  # 30 minutes
    'quality_scores': 7200,  # 2 hours
    'workflow_status': 300   # 5 minutes
}
```

### 5. External Integrations

#### NPI Registry API Integration
```python
class NPIRegistryClient:
    def __init__(self):
        self.base_url = "https://npiregistry.cms.hhs.gov/api/"
        self.rate_limiter = RateLimiter(requests_per_minute=60)

    async def lookup_provider(self, npi: str) -> Dict:
        # NPI lookup implementation
        pass
```

#### Google Maps API Integration
```python
class GoogleMapsClient:
    def __init__(self):
        self.client = googlemaps.Client(key=settings.GOOGLE_MAPS_API_KEY)

    async def validate_address(self, address: str) -> Dict:
        # Address validation implementation
        pass
```

#### Web Scraping Framework
```python
class WebScraper:
    def __init__(self):
        self.session = aiohttp.ClientSession()
        self.rate_limiter = RateLimiter(requests_per_minute=30)

    async def scrape_provider_website(self, url: str) -> Dict:
        # Web scraping implementation
        pass
```

### 6. Task Queue (Celery)

#### Task Types
```python
# Validation tasks
@celery_app.task
async def validate_provider_contact_info(provider_id: str):
    pass

@celery_app.task
async def validate_provider_credentials(provider_id: str):
    pass

# Enrichment tasks
@celery_app.task
async def enrich_provider_data(provider_id: str):
    pass

# Quality assurance tasks
@celery_app.task
async def calculate_quality_metrics(provider_id: str):
    pass

# Workflow tasks
@celery_app.task
async def execute_validation_workflow(workflow_id: str):
    pass
```

## Data Flow

### 1. Provider Validation Workflow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Orchestrator
    participant ValidationAgent
    participant NPIRegistry
    participant GoogleMaps
    participant Database

    Client->>API: POST /validate-providers
    API->>Orchestrator: Initialize validation workflow
    Orchestrator->>Database: Store workflow record

    loop For each provider
        Orchestrator->>ValidationAgent: Validate provider
        ValidationAgent->>NPIRegistry: Lookup NPI data
        ValidationAgent->>GoogleMaps: Validate address
        ValidationAgent->>Database: Store validation results
        ValidationAgent->>Orchestrator: Return results
    end

    Orchestrator->>API: Workflow complete
    API->>Client: Return validation summary
```

### 2. Data Enrichment Flow

```mermaid
sequenceDiagram
    participant Orchestrator
    participant EnrichmentAgent
    participant OpenAI
    participant WebScraper
    participant Database

    Orchestrator->>EnrichmentAgent: Enrich provider data
    EnrichmentAgent->>WebScraper: Scrape provider website
    EnrichmentAgent->>OpenAI: Extract structured data
    EnrichmentAgent->>Database: Store enriched data
    EnrichmentAgent->>Orchestrator: Return enriched data
```

## Scalability Considerations

### Horizontal Scaling
- **API Layer**: Multiple FastAPI instances behind load balancer
- **Worker Nodes**: Celery workers on separate machines
- **Database**: Read replicas for query distribution
- **Cache**: Redis cluster for distributed caching

### Vertical Scaling
- **Memory**: In-memory caching of frequently accessed data
- **CPU**: Async processing for I/O bound operations
- **Storage**: SSD storage for database performance

### Performance Optimization
- **Connection Pooling**: Database connection pooling
- **Request Batching**: Batch external API requests
- **Caching**: Multi-layer caching strategy
- **Indexing**: Database indexes on frequently queried fields

## Security Architecture

### Data Protection
- **Encryption at Rest**: Database encryption
- **Encryption in Transit**: TLS/SSL for all communications
- **PII Redaction**: Automatic sensitive data masking
- **Access Logging**: Comprehensive audit trails

### API Security
- **Authentication**: JWT token-based authentication
- **Authorization**: Role-based access control
- **Rate Limiting**: Request throttling and DDoS protection
- **Input Validation**: Request validation and sanitization

### Infrastructure Security
- **Network Isolation**: VPC with private subnets
- **Firewall Rules**: Restricted access to databases
- **Secret Management**: Environment-based configuration
- **Container Security**: Minimal base images and security scanning

## Monitoring and Observability

### Metrics Collection
```python
# Prometheus metrics
VALIDATION_COUNTER = Counter('validations_total', 'Total validations performed')
VALIDATION_HISTOGRAM = Histogram('validation_duration_seconds', 'Validation duration')
CONFIDENCE_GAUGE = Gauge('avg_confidence_score', 'Average confidence score')
ERROR_COUNTER = Counter('validation_errors_total', 'Total validation errors')
```

### Logging Strategy
```python
import structlog

logger = structlog.get_logger()

# Structured logging
logger.info(
    "provider_validation_completed",
    provider_id=provider_id,
    confidence_score=confidence_score,
    validation_time=validation_time,
    sources_checked=sources_checked
)
```

### Health Checks
```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": await check_database_health(),
        "redis": await check_redis_health(),
        "external_apis": await check_external_apis()
    }
```

## Deployment Architecture

### Container Strategy
```dockerfile
# Multi-stage build for optimized images
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.11-slim
COPY --from=builder /app /app
COPY src/ /app/src/
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Service Orchestration
- **Development**: Docker Compose
- **Production**: Kubernetes with Helm charts
- **CI/CD**: GitHub Actions with automated testing
- **Infrastructure**: Terraform for cloud resources

This architecture provides a robust, scalable foundation for the healthcare provider validation system while maintaining flexibility for future enhancements.