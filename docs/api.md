# API Documentation

## Overview

The Healthcare Provider Validation API provides endpoints for managing provider data validation workflows, accessing validation results, and monitoring system health.

## Base URL
```
Development: http://localhost:8000
Production: https://api.provider-validation.com
```

## Authentication

All API endpoints require authentication using JWT tokens.

### Obtaining Access Token
```http
POST /auth/token
Content-Type: application/json

{
    "username": "your_username",
    "password": "your_password"
}
```

**Response:**
```json
{
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "token_type": "bearer",
    "expires_in": 1800
}
```

### Using Access Token
Include the token in the Authorization header:
```http
Authorization: Bearer <access_token>
```

## Core Endpoints

### Provider Management

#### Get All Providers
```http
GET /providers
```

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 50, max: 100)
- `specialty`: Filter by specialty
- `state`: Filter by state
- `status`: Filter by validation status

**Response:**
```json
{
    "providers": [
        {
            "id": "123e4567-e89b-12d3-a456-426614174000",
            "npi": "1234567890",
            "first_name": "John",
            "last_name": "Doe",
            "organization_name": "ABC Medical Center",
            "phone": "+1-555-123-4567",
            "email": "john.doe@abcmedical.com",
            "address": {
                "line1": "123 Medical Drive",
                "line2": "Suite 100",
                "city": "Healthcare City",
                "state": "CA",
                "zip_code": "90210"
            },
            "specialties": ["Internal Medicine", "Cardiology"],
            "licenses": [
                {
                    "license_number": "MD12345",
                    "state": "CA",
                    "expiration_date": "2025-12-31"
                }
            ],
            "validation_status": "validated",
            "confidence_score": 0.95,
            "last_validated": "2024-01-15T10:30:00Z"
        }
    ],
    "pagination": {
        "page": 1,
        "limit": 50,
        "total": 1247,
        "pages": 25
    }
}
```

#### Get Provider by ID
```http
GET /providers/{provider_id}
```

**Response:**
```json
{
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "npi": "1234567890",
    "first_name": "John",
    "last_name": "Doe",
    "validation_history": [
        {
            "validation_type": "contact_info",
            "status": "validated",
            "confidence_score": 0.95,
            "validated_at": "2024-01-15T10:30:00Z",
            "sources": ["npi_registry", "google_maps", "provider_website"]
        }
    ],
    "quality_metrics": {
        "accuracy_score": 0.92,
        "completeness_score": 0.88,
        "consistency_score": 0.95,
        "freshness_score": 0.90,
        "overall_score": 0.91
    }
}
```

#### Create Provider
```http
POST /providers
Content-Type: application/json

{
    "npi": "1234567890",
    "first_name": "Jane",
    "last_name": "Smith",
    "organization_name": "XYZ Clinic",
    "phone": "+1-555-987-6543",
    "email": "jane.smith@xyzclinic.com",
    "address": {
        "line1": "456 Health Street",
        "city": "Medical Town",
        "state": "NY",
        "zip_code": "10001"
    },
    "specialties": ["Family Medicine"],
    "licenses": [
        {
            "license_number": "NY98765",
            "state": "NY",
            "expiration_date": "2025-06-30"
        }
    ]
}
```

#### Update Provider
```http
PUT /providers/{provider_id}
Content-Type: application/json

{
    "phone": "+1-555-987-6544",
    "email": "jane.smith@newclinic.com"
}
```

### Validation Workflows

#### Start Validation Workflow
```http
POST /validation/workflows
Content-Type: application/json

{
    "name": "Daily Provider Validation",
    "provider_filters": {
        "states": ["CA", "NY", "TX"],
        "last_validated_before": "2024-01-01"
    },
    "validation_types": ["contact_info", "credentials", "license_status"],
    "priority": "high"
}
```

**Response:**
```json
{
    "workflow_id": "workflow_123e4567-e89b-12d3-a456-426614174000",
    "status": "started",
    "total_providers": 250,
    "estimated_completion": "2024-01-15T11:00:00Z"
}
```

#### Get Workflow Status
```http
GET /validation/workflows/{workflow_id}
```

**Response:**
```json
{
    "workflow_id": "workflow_123e4567-e89b-12d3-a456-426614174000",
    "name": "Daily Provider Validation",
    "status": "in_progress",
    "progress": {
        "total_providers": 250,
        "validated_providers": 147,
        "failed_validations": 3,
        "completion_percentage": 58.8
    },
    "started_at": "2024-01-15T10:00:00Z",
    "estimated_completion": "2024-01-15T11:00:00Z",
    "statistics": {
        "avg_confidence_score": 0.87,
        "high_confidence_count": 120,
        "manual_review_required": 15
    }
}
```

#### Get Workflow Results
```http
GET /validation/workflows/{workflow_id}/results
```

**Response:**
```json
{
    "workflow_id": "workflow_123e4567-e89b-12d3-a456-426614174000",
    "results": [
        {
            "provider_id": "123e4567-e89b-12d3-a456-426614174000",
            "validation_results": {
                "contact_info": {
                    "status": "validated",
                    "confidence_score": 0.95,
                    "changes_detected": false
                },
                "credentials": {
                    "status": "validated",
                    "confidence_score": 0.88,
                    "changes_detected": true,
                    "changes": ["specialty_added"]
                }
            },
            "quality_score": 0.91,
            "manual_review_required": false
        }
    ],
    "summary": {
        "total_validated": 247,
        "high_confidence": 220,
        "manual_review_required": 18,
        "failed_validations": 3,
        "avg_confidence_score": 0.87
    }
}
```

### Validation Operations

#### Validate Single Provider
```http
POST /validation/providers/{provider_id}/validate
Content-Type: application/json

{
    "validation_types": ["contact_info", "credentials"],
    "force_refresh": true
}
```

#### Get Validation History
```http
GET /validation/providers/{provider_id}/history
```

#### Bulk Validation
```http
POST /validation/bulk
Content-Type: application/json

{
    "provider_ids": [
        "123e4567-e89b-12d3-a456-426614174000",
        "234e5678-e89b-12d3-a456-426614174001"
    ],
    "validation_types": ["contact_info", "license_status"]
}
```

### Quality Metrics

#### Get Quality Dashboard
```http
GET /quality/dashboard
```

**Response:**
```json
{
    "overall_metrics": {
        "total_providers": 1247,
        "validated_providers": 1180,
        "avg_confidence_score": 0.87,
        "providers_requiring_review": 67
    },
    "quality_breakdown": {
        "high_quality": 850,
        "medium_quality": 330,
        "low_quality": 67
    },
    "trending": {
        "confidence_score_trend": [0.85, 0.86, 0.87],
        "validation_volume_trend": [245, 267, 298]
    }
}
```

#### Get Provider Quality Scores
```http
GET /quality/providers/{provider_id}/scores
```

#### Get Quality Reports
```http
GET /quality/reports
```

### Manual Review Queue

#### Get Review Queue
```http
GET /review/queue
```

**Response:**
```json
{
    "queue_items": [
        {
            "provider_id": "123e4567-e89b-12d3-a456-426614174000",
            "priority": "high",
            "reason": "low_confidence_score",
            "confidence_score": 0.45,
            "validation_issues": [
                "phone_number_disconnected",
                "address_verification_failed"
            ],
            "created_at": "2024-01-15T10:30:00Z"
        }
    ],
    "queue_statistics": {
        "total_items": 67,
        "high_priority": 15,
        "medium_priority": 32,
        "low_priority": 20
    }
}
```

#### Update Review Item
```http
PUT /review/queue/{provider_id}
Content-Type: application/json

{
    "status": "reviewed",
    "resolution": "provider_contacted",
    "notes": "Updated phone number confirmed by provider",
    "reviewer": "john.reviewer@company.com"
}
```

### Reports

#### Generate Validation Report
```http
POST /reports/validation
Content-Type: application/json

{
    "report_type": "summary",
    "date_range": {
        "start_date": "2024-01-01",
        "end_date": "2024-01-31"
    },
    "filters": {
        "states": ["CA", "NY"],
        "specialties": ["Cardiology", "Internal Medicine"]
    },
    "format": "pdf"
}
```

**Response:**
```json
{
    "report_id": "report_123e4567-e89b-12d3-a456-426614174000",
    "status": "generating",
    "estimated_completion": "2024-01-15T10:35:00Z"
}
```

#### Download Report
```http
GET /reports/{report_id}/download
```

### System Health

#### Health Check
```http
GET /health
```

**Response:**
```json
{
    "status": "healthy",
    "timestamp": "2024-01-15T10:30:00Z",
    "services": {
        "database": "healthy",
        "redis": "healthy",
        "celery_workers": "healthy",
        "external_apis": {
            "npi_registry": "healthy",
            "google_maps": "healthy"
        }
    },
    "metrics": {
        "active_workflows": 3,
        "queue_length": 67,
        "avg_response_time": 245
    }
}
```

#### System Metrics
```http
GET /metrics
```

**Response:**
```json
{
    "validation_metrics": {
        "total_validations_today": 1247,
        "successful_validations": 1180,
        "failed_validations": 67,
        "avg_validation_time": 2.3
    },
    "performance_metrics": {
        "avg_response_time": 245,
        "requests_per_minute": 87,
        "error_rate": 0.02
    },
    "resource_metrics": {
        "cpu_usage": 45.7,
        "memory_usage": 62.3,
        "disk_usage": 78.1
    }
}
```

## Error Handling

### Error Response Format
```json
{
    "error": {
        "code": "VALIDATION_FAILED",
        "message": "Provider validation failed due to invalid NPI number",
        "details": {
            "npi": "Invalid NPI format",
            "field": "npi",
            "value": "invalid_npi"
        },
        "timestamp": "2024-01-15T10:30:00Z"
    }
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `UNAUTHORIZED` | 401 | Authentication required |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource not found |
| `VALIDATION_ERROR` | 422 | Request validation failed |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `EXTERNAL_API_ERROR` | 502 | External service unavailable |
| `INTERNAL_ERROR` | 500 | Internal server error |

## Rate Limiting

The API implements rate limiting to ensure fair usage:

- **Standard users**: 1000 requests per hour
- **Premium users**: 5000 requests per hour
- **Bulk operations**: Separate limits apply

Rate limit headers are included in all responses:
```http
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1642248600
```

## Webhooks

### Webhook Configuration
```http
POST /webhooks
Content-Type: application/json

{
    "url": "https://your-app.com/webhooks/validation",
    "events": ["validation.completed", "workflow.finished"],
    "secret": "your_webhook_secret"
}
```

### Webhook Events

#### Validation Completed
```json
{
    "event": "validation.completed",
    "provider_id": "123e4567-e89b-12d3-a456-426614174000",
    "validation_type": "contact_info",
    "status": "validated",
    "confidence_score": 0.95,
    "timestamp": "2024-01-15T10:30:00Z"
}
```

#### Workflow Finished
```json
{
    "event": "workflow.finished",
    "workflow_id": "workflow_123e4567-e89b-12d3-a456-426614174000",
    "status": "completed",
    "summary": {
        "total_providers": 250,
        "validated_providers": 245,
        "failed_validations": 5
    },
    "timestamp": "2024-01-15T11:00:00Z"
}
```

## SDKs and Client Libraries

### Python SDK
```python
from provider_validation import ProviderValidationClient

client = ProviderValidationClient(
    api_key="your_api_key",
    base_url="https://api.provider-validation.com"
)

# Validate a provider
result = client.validate_provider("provider_id")
print(f"Confidence Score: {result.confidence_score}")

# Start a workflow
workflow = client.start_validation_workflow(
    name="Daily Validation",
    provider_filters={"state": "CA"}
)
```

### JavaScript SDK
```javascript
import { ProviderValidationClient } from '@provider-validation/js-sdk';

const client = new ProviderValidationClient({
    apiKey: 'your_api_key',
    baseUrl: 'https://api.provider-validation.com'
});

// Validate a provider
const result = await client.validateProvider('provider_id');
console.log(`Confidence Score: ${result.confidenceScore}`);
```

## Postman Collection

A comprehensive Postman collection is available for testing all API endpoints:

[Download Postman Collection](./postman/Provider-Validation-API.postman_collection.json)

## OpenAPI Specification

The complete OpenAPI 3.0 specification is available at:
- Interactive docs: `{base_url}/docs`
- OpenAPI JSON: `{base_url}/openapi.json`
- ReDoc: `{base_url}/redoc`