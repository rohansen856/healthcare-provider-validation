from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Dict, Any, Optional
import uvicorn
import logging
from datetime import datetime
import asyncio

# Import our models and agents
from ..core.models.provider import (
    Provider, ValidationResult, QualityMetric, ValidationWorkflow,
    ProviderCreate, ProviderResponse, ValidationResultResponse,
    QualityMetricResponse, WorkflowResponse
)
from ..agents.validation.data_validation_agent import DataValidationAgent
from ..agents.base_agent import AgentOrchestrator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Healthcare Provider Validation API",
    description="API for healthcare provider data validation and directory management",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # React frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for agents and data (in production, use proper database)
agent_orchestrator = AgentOrchestrator()
validation_agent = DataValidationAgent()
agent_orchestrator.register_agent(validation_agent)

# In-memory storage for demo (replace with database in production)
providers_db: Dict[str, Dict[str, Any]] = {}
workflows_db: Dict[str, Dict[str, Any]] = {}
validation_results_db: List[Dict[str, Any]] = []

@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    logger.info("Healthcare Provider Validation API starting up...")

    # Load some sample data for demo
    await load_sample_data()

    logger.info("API startup complete")

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on shutdown."""
    logger.info("Shutting down API...")
    await validation_agent.cleanup()

async def load_sample_data():
    """Load sample provider data for demo purposes."""
    try:
        # Import here to avoid circular imports
        from ..core.config.simple_config import MEDICAL_SPECIALTIES, US_STATES, INSURANCE_NETWORKS

        # Generate some sample providers
        sample_providers = [
            {
                "id": "provider_001",
                "npi": "1234567893",
                "first_name": "John",
                "last_name": "Doe",
                "organization_name": None,
                "phone": "+1-555-123-4567",
                "email": "john.doe@example.com",
                "website": "https://www.johndoe-md.com",
                "address_line1": "123 Medical Drive",
                "address_line2": "Suite 100",
                "city": "Healthcare City",
                "state": "CA",
                "zip_code": "90210",
                "specialties": ["Internal Medicine", "Cardiology"],
                "licenses": [{"license_number": "CA12345", "state": "CA", "license_type": "Medical License", "expiration_date": "2025-12-31", "status": "active"}],
                "certifications": [],
                "insurance_networks": ["Blue Cross Blue Shield", "Aetna", "Cigna"],
                "hospital_affiliations": ["Cedars-Sinai Medical Center"],
                "validation_status": "validated",
                "confidence_score": 0.95,
                "last_validated": "2024-01-15T10:30:00Z",
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-15T10:30:00Z",
                "is_active": True
            },
            {
                "id": "provider_002",
                "npi": "9876543210",
                "first_name": "Jane",
                "last_name": "Smith",
                "organization_name": None,
                "phone": "+1-555-987-6543",
                "email": "jane.smith@example.com",
                "website": None,
                "address_line1": "456 Health Avenue",
                "address_line2": None,
                "city": "Medical Town",
                "state": "NY",
                "zip_code": "10001",
                "specialties": ["Pediatrics", "Family Medicine"],
                "licenses": [{"license_number": "NY67890", "state": "NY", "license_type": "Medical License", "expiration_date": "2025-06-30", "status": "active"}],
                "certifications": [],
                "insurance_networks": ["United Healthcare", "Humana"],
                "hospital_affiliations": ["NYU Langone Hospitals"],
                "validation_status": "pending",
                "confidence_score": None,
                "last_validated": None,
                "created_at": "2024-01-10T00:00:00Z",
                "updated_at": "2024-01-10T00:00:00Z",
                "is_active": True
            },
            {
                "id": "provider_003",
                "npi": "5555555555",
                "first_name": None,
                "last_name": None,
                "organization_name": "ABC Medical Center",
                "phone": "+1-555-000-0000",
                "email": "info@abcmedical.com",
                "website": "https://www.abcmedical.com",
                "address_line1": "789 Hospital Boulevard",
                "address_line2": None,
                "city": "Health City",
                "state": "TX",
                "zip_code": "77001",
                "specialties": ["Emergency Medicine", "Surgery"],
                "licenses": [{"license_number": "TX11111", "state": "TX", "license_type": "Medical License", "expiration_date": "2025-03-31", "status": "active"}],
                "certifications": [],
                "insurance_networks": ["Medicare", "Medicaid", "Blue Cross Blue Shield"],
                "hospital_affiliations": ["HCA Healthcare"],
                "validation_status": "failed",
                "confidence_score": 0.25,
                "last_validated": "2024-01-14T15:00:00Z",
                "created_at": "2023-12-01T00:00:00Z",
                "updated_at": "2024-01-14T15:00:00Z",
                "is_active": True
            }
        ]

        for provider in sample_providers:
            providers_db[provider["id"]] = provider

        logger.info(f"Loaded {len(sample_providers)} sample providers")

    except Exception as e:
        logger.error(f"Error loading sample data: {e}")

# Health check endpoint
@app.get("/health")
async def health_check():
    """API health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Healthcare Provider Validation API",
        "version": "1.0.0"
    }

# Provider endpoints
@app.get("/api/providers", response_model=Dict[str, Any])
async def get_providers(
    page: int = 1,
    limit: int = 50,
    search: Optional[str] = None,
    specialty: Optional[str] = None,
    state: Optional[str] = None,
    status: Optional[str] = None
):
    """Get paginated list of providers with optional filtering."""
    try:
        # Filter providers based on query parameters
        filtered_providers = list(providers_db.values())

        if search:
            filtered_providers = [
                p for p in filtered_providers
                if (search.lower() in (p.get("first_name", "") + " " + p.get("last_name", "")).lower() or
                    search.lower() in (p.get("organization_name") or "").lower() or
                    search in p.get("npi", ""))
            ]

        if specialty:
            filtered_providers = [
                p for p in filtered_providers
                if specialty in p.get("specialties", [])
            ]

        if state:
            filtered_providers = [
                p for p in filtered_providers
                if p.get("state") == state
            ]

        if status:
            filtered_providers = [
                p for p in filtered_providers
                if p.get("validation_status") == status
            ]

        # Pagination
        total = len(filtered_providers)
        start = (page - 1) * limit
        end = start + limit
        providers = filtered_providers[start:end]

        return {
            "providers": providers,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit
            }
        }

    except Exception as e:
        logger.error(f"Error getting providers: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/providers/{provider_id}", response_model=Dict[str, Any])
async def get_provider(provider_id: str):
    """Get detailed provider information."""
    try:
        if provider_id not in providers_db:
            raise HTTPException(status_code=404, detail="Provider not found")

        provider = providers_db[provider_id]

        # Get validation history (mock data for now)
        validation_history = [
            {
                "validation_type": "contact_info",
                "status": "validated",
                "confidence_score": 0.95,
                "validated_at": "2024-01-15T10:30:00Z",
                "sources": ["npi_registry", "website_check", "phone_validation"]
            },
            {
                "validation_type": "credentials",
                "status": "validated",
                "confidence_score": 0.88,
                "validated_at": "2024-01-15T10:30:00Z",
                "sources": ["npi_registry", "state_medical_board"]
            }
        ]

        # Quality metrics (mock data)
        quality_metrics = {
            "accuracy_score": 0.92,
            "completeness_score": 0.88,
            "consistency_score": 0.95,
            "freshness_score": 0.90,
            "overall_score": 0.91
        }

        return {
            **provider,
            "validation_history": validation_history,
            "quality_metrics": quality_metrics
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting provider {provider_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/providers", response_model=Dict[str, Any])
async def create_provider(provider_data: Dict[str, Any]):
    """Create a new provider."""
    try:
        # Generate new provider ID
        provider_id = f"provider_{len(providers_db) + 1:03d}"

        # Add metadata
        now = datetime.now().isoformat()
        provider_data.update({
            "id": provider_id,
            "validation_status": "pending",
            "confidence_score": None,
            "last_validated": None,
            "created_at": now,
            "updated_at": now,
            "is_active": True
        })

        providers_db[provider_id] = provider_data

        return {
            "message": "Provider created successfully",
            "provider_id": provider_id,
            "provider": provider_data
        }

    except Exception as e:
        logger.error(f"Error creating provider: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Validation workflow endpoints
@app.post("/api/validation/workflows", response_model=Dict[str, Any])
async def start_validation_workflow(workflow_data: Dict[str, Any]):
    """Start a new validation workflow."""
    try:
        # Generate workflow ID
        workflow_id = f"workflow_{len(workflows_db) + 1:03d}"

        # Get providers to validate based on filters
        providers_to_validate = list(providers_db.values())

        # Apply filters if provided
        filters = workflow_data.get("provider_filters", {})
        if filters.get("states"):
            providers_to_validate = [
                p for p in providers_to_validate
                if p.get("state") in filters["states"]
            ]

        # Create workflow record
        workflow = {
            "id": workflow_id,
            "name": workflow_data.get("name", "Provider Validation Workflow"),
            "status": "started",
            "workflow_config": workflow_data,
            "total_providers": len(providers_to_validate),
            "validated_providers": 0,
            "failed_providers": 0,
            "avg_confidence_score": None,
            "started_at": datetime.now().isoformat(),
            "completed_at": None,
            "estimated_completion": None
        }

        workflows_db[workflow_id] = workflow

        # Start validation process asynchronously (simplified for demo)
        asyncio.create_task(process_validation_workflow(workflow_id, providers_to_validate))

        return {
            "workflow_id": workflow_id,
            "status": "started",
            "total_providers": len(providers_to_validate),
            "message": "Validation workflow started successfully"
        }

    except Exception as e:
        logger.error(f"Error starting validation workflow: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

async def process_validation_workflow(workflow_id: str, providers_to_validate: List[Dict[str, Any]]):
    """Process validation workflow asynchronously."""
    try:
        workflow = workflows_db[workflow_id]
        workflow["status"] = "running"

        validated_count = 0
        total_confidence = 0.0

        for provider in providers_to_validate:
            try:
                # Simulate validation process
                await asyncio.sleep(0.1)  # Simulate processing time

                # Update provider validation status
                confidence_score = 0.8 + (0.2 * (validated_count % 5) / 4)  # Mock score
                providers_db[provider["id"]]["validation_status"] = "validated"
                providers_db[provider["id"]]["confidence_score"] = confidence_score
                providers_db[provider["id"]]["last_validated"] = datetime.now().isoformat()

                validated_count += 1
                total_confidence += confidence_score

                # Update workflow progress
                workflow["validated_providers"] = validated_count
                workflow["avg_confidence_score"] = total_confidence / validated_count

            except Exception as e:
                logger.error(f"Error validating provider {provider['id']}: {e}")
                workflow["failed_providers"] += 1

        # Mark workflow as completed
        workflow["status"] = "completed"
        workflow["completed_at"] = datetime.now().isoformat()

        logger.info(f"Workflow {workflow_id} completed: {validated_count} providers validated")

    except Exception as e:
        logger.error(f"Error processing workflow {workflow_id}: {e}")
        if workflow_id in workflows_db:
            workflows_db[workflow_id]["status"] = "failed"

@app.get("/api/validation/workflows/{workflow_id}", response_model=Dict[str, Any])
async def get_workflow_status(workflow_id: str):
    """Get validation workflow status."""
    try:
        if workflow_id not in workflows_db:
            raise HTTPException(status_code=404, detail="Workflow not found")

        workflow = workflows_db[workflow_id]

        # Calculate progress percentage
        progress = {
            "total_providers": workflow["total_providers"],
            "validated_providers": workflow["validated_providers"],
            "failed_validations": workflow["failed_providers"],
            "completion_percentage": (workflow["validated_providers"] / workflow["total_providers"] * 100) if workflow["total_providers"] > 0 else 0
        }

        return {
            **workflow,
            "progress": progress
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting workflow status {workflow_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Quality dashboard endpoints
@app.get("/api/quality/dashboard", response_model=Dict[str, Any])
async def get_quality_dashboard():
    """Get quality dashboard metrics."""
    try:
        total_providers = len(providers_db)
        validated_providers = len([p for p in providers_db.values() if p.get("validation_status") == "validated"])

        # Calculate average confidence score
        validated_with_scores = [
            p for p in providers_db.values()
            if p.get("confidence_score") is not None
        ]
        avg_confidence = sum(p["confidence_score"] for p in validated_with_scores) / len(validated_with_scores) if validated_with_scores else 0

        # Quality breakdown
        high_quality = len([p for p in validated_with_scores if p["confidence_score"] > 0.8])
        medium_quality = len([p for p in validated_with_scores if 0.5 <= p["confidence_score"] <= 0.8])
        low_quality = len([p for p in validated_with_scores if p["confidence_score"] < 0.5])

        providers_requiring_review = len([p for p in providers_db.values() if p.get("validation_status") in ["pending", "failed"]])

        return {
            "overall_metrics": {
                "total_providers": total_providers,
                "validated_providers": validated_providers,
                "avg_confidence_score": round(avg_confidence, 2),
                "providers_requiring_review": providers_requiring_review
            },
            "quality_breakdown": {
                "high_quality": high_quality,
                "medium_quality": medium_quality,
                "low_quality": low_quality
            },
            "trending": {
                "confidence_score_trend": [0.85, 0.86, 0.87, round(avg_confidence, 2)],
                "validation_volume_trend": [245, 267, 298, validated_providers]
            }
        }

    except Exception as e:
        logger.error(f"Error getting quality dashboard: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Manual review queue endpoints
@app.get("/api/review/queue", response_model=Dict[str, Any])
async def get_review_queue():
    """Get manual review queue."""
    try:
        # Get providers needing review
        review_items = []

        for provider in providers_db.values():
            if provider.get("validation_status") in ["pending", "failed"] or (provider.get("confidence_score") or 1.0) < 0.5:
                priority = "high" if provider.get("validation_status") == "failed" else "medium"
                if provider.get("confidence_score") and provider["confidence_score"] < 0.3:
                    priority = "high"
                elif not provider.get("confidence_score"):
                    priority = "medium"
                else:
                    priority = "low"

                issues = []
                if provider.get("validation_status") == "failed":
                    issues.append("validation_failed")
                if provider.get("confidence_score") and provider["confidence_score"] < 0.5:
                    issues.append("low_confidence_score")
                if not provider.get("last_validated"):
                    issues.append("never_validated")

                review_items.append({
                    "provider_id": provider["id"],
                    "provider_name": f"{provider.get('first_name', '')} {provider.get('last_name', '')}".strip() or provider.get('organization_name'),
                    "priority": priority,
                    "reason": "low_confidence_score" if provider.get("confidence_score") and provider["confidence_score"] < 0.5 else "validation_failed",
                    "confidence_score": provider.get("confidence_score"),
                    "validation_issues": issues,
                    "created_at": provider.get("updated_at", provider.get("created_at"))
                })

        # Sort by priority
        priority_order = {"high": 0, "medium": 1, "low": 2}
        review_items.sort(key=lambda x: priority_order.get(x["priority"], 3))

        # Calculate statistics
        high_priority = len([item for item in review_items if item["priority"] == "high"])
        medium_priority = len([item for item in review_items if item["priority"] == "medium"])
        low_priority = len([item for item in review_items if item["priority"] == "low"])

        return {
            "queue_items": review_items,
            "queue_statistics": {
                "total_items": len(review_items),
                "high_priority": high_priority,
                "medium_priority": medium_priority,
                "low_priority": low_priority
            }
        }

    except Exception as e:
        logger.error(f"Error getting review queue: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# System metrics endpoint
@app.get("/api/metrics", response_model=Dict[str, Any])
async def get_system_metrics():
    """Get system performance metrics."""
    try:
        total_validations_today = len([p for p in providers_db.values() if p.get("last_validated")])
        successful_validations = len([p for p in providers_db.values() if p.get("validation_status") == "validated"])
        failed_validations = len([p for p in providers_db.values() if p.get("validation_status") == "failed"])

        return {
            "validation_metrics": {
                "total_validations_today": total_validations_today,
                "successful_validations": successful_validations,
                "failed_validations": failed_validations,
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

    except Exception as e:
        logger.error(f"Error getting system metrics: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Single provider validation endpoint
@app.post("/api/validation/providers/{provider_id}/validate")
async def validate_single_provider(provider_id: str, validation_request: Dict[str, Any]):
    """Validate a single provider."""
    try:
        if provider_id not in providers_db:
            raise HTTPException(status_code=404, detail="Provider not found")

        provider = providers_db[provider_id]

        # Run validation using our agent
        result = await validation_agent.process(provider, f"validate_{provider_id}")

        # Update provider record
        providers_db[provider_id]["validation_status"] = result.status
        providers_db[provider_id]["confidence_score"] = result.confidence_score
        providers_db[provider_id]["last_validated"] = datetime.now().isoformat()

        return {
            "message": "Provider validation completed",
            "provider_id": provider_id,
            "validation_result": {
                "status": result.status,
                "confidence_score": result.confidence_score,
                "issues_found": result.issues_found,
                "sources_used": result.sources_used,
                "processing_time": result.processing_time
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error validating provider {provider_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)