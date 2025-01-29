from sqlalchemy import Column, String, DateTime, JSON, Boolean, Float, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid

Base = declarative_base()

class Provider(Base):
    __tablename__ = "providers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    npi = Column(String(10), unique=True, index=True)
    first_name = Column(String(255))
    last_name = Column(String(255))
    middle_name = Column(String(255), nullable=True)
    organization_name = Column(String(500), nullable=True)

    # Contact Information
    phone = Column(String(20))
    email = Column(String(255))
    website = Column(String(500), nullable=True)

    # Address Information
    address_line1 = Column(String(500))
    address_line2 = Column(String(500), nullable=True)
    city = Column(String(255))
    state = Column(String(2))
    zip_code = Column(String(10))

    # Professional Information
    specialties = Column(JSON)  # List of specialties
    licenses = Column(JSON)     # List of license objects
    certifications = Column(JSON, nullable=True)  # List of board certifications

    # Network Information
    insurance_networks = Column(JSON, nullable=True)  # List of insurance networks
    hospital_affiliations = Column(JSON, nullable=True)  # List of hospital affiliations

    # Validation Status
    validation_status = Column(String(20), default="pending")  # pending, validated, failed
    confidence_score = Column(Float, nullable=True)
    last_validated = Column(DateTime, nullable=True)

    # Metadata
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    is_active = Column(Boolean, default=True)

class ValidationResult(Base):
    __tablename__ = "validation_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    provider_id = Column(UUID(as_uuid=True), index=True)
    validation_type = Column(String(50))  # contact_info, credentials, license_status
    status = Column(String(20))  # validated, failed, pending
    confidence_score = Column(Float)

    # Validation Details
    validation_data = Column(JSON)  # Detailed validation results
    sources_checked = Column(JSON)  # List of sources used for validation
    issues_found = Column(JSON, nullable=True)  # List of issues discovered

    # Metadata
    validated_at = Column(DateTime, default=func.now())
    validator_agent = Column(String(50))  # Which agent performed the validation

class QualityMetric(Base):
    __tablename__ = "quality_metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    provider_id = Column(UUID(as_uuid=True), index=True)

    # Quality Scores (0.0 - 1.0)
    accuracy_score = Column(Float)
    completeness_score = Column(Float)
    consistency_score = Column(Float)
    freshness_score = Column(Float)
    overall_score = Column(Float)

    # Metadata
    calculated_at = Column(DateTime, default=func.now())

class ValidationWorkflow(Base):
    __tablename__ = "validation_workflows"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255))
    status = Column(String(20))  # pending, running, completed, failed

    # Workflow Configuration
    workflow_config = Column(JSON)  # Configuration parameters
    provider_filters = Column(JSON)  # Filters used to select providers
    validation_types = Column(JSON)  # Types of validation to perform

    # Progress Tracking
    total_providers = Column(Integer, default=0)
    validated_providers = Column(Integer, default=0)
    failed_providers = Column(Integer, default=0)

    # Quality Metrics
    avg_confidence_score = Column(Float, nullable=True)

    # Timing
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    estimated_completion = Column(DateTime, nullable=True)

# Pydantic Models for API

class AddressModel(BaseModel):
    line1: str
    line2: Optional[str] = None
    city: str
    state: str
    zip_code: str

class LicenseModel(BaseModel):
    license_number: str
    state: str
    license_type: str
    expiration_date: str
    status: str = "active"

class CertificationModel(BaseModel):
    board_name: str
    certification_number: str
    expiration_date: str
    status: str = "active"

class ProviderCreate(BaseModel):
    npi: str = Field(..., min_length=10, max_length=10)
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    organization_name: Optional[str] = None

    # Contact Information
    phone: str
    email: EmailStr
    website: Optional[str] = None

    # Address
    address: AddressModel

    # Professional Information
    specialties: List[str]
    licenses: List[LicenseModel]
    certifications: Optional[List[CertificationModel]] = []

    # Network Information
    insurance_networks: Optional[List[str]] = []
    hospital_affiliations: Optional[List[str]] = []

class ProviderResponse(BaseModel):
    id: uuid.UUID
    npi: str
    first_name: str
    last_name: str
    middle_name: Optional[str]
    organization_name: Optional[str]

    # Contact Information
    phone: str
    email: str
    website: Optional[str]

    # Address
    address_line1: str
    address_line2: Optional[str]
    city: str
    state: str
    zip_code: str

    # Professional Information
    specialties: List[str]
    licenses: List[Dict[str, Any]]
    certifications: Optional[List[Dict[str, Any]]]

    # Network Information
    insurance_networks: Optional[List[str]]
    hospital_affiliations: Optional[List[str]]

    # Validation Status
    validation_status: str
    confidence_score: Optional[float]
    last_validated: Optional[datetime]

    # Metadata
    created_at: datetime
    updated_at: datetime
    is_active: bool

    class Config:
        from_attributes = True

class ValidationResultResponse(BaseModel):
    id: uuid.UUID
    provider_id: uuid.UUID
    validation_type: str
    status: str
    confidence_score: float
    validation_data: Dict[str, Any]
    sources_checked: List[str]
    issues_found: Optional[List[str]]
    validated_at: datetime
    validator_agent: str

    class Config:
        from_attributes = True

class QualityMetricResponse(BaseModel):
    id: uuid.UUID
    provider_id: uuid.UUID
    accuracy_score: float
    completeness_score: float
    consistency_score: float
    freshness_score: float
    overall_score: float
    calculated_at: datetime

    class Config:
        from_attributes = True

class WorkflowResponse(BaseModel):
    id: uuid.UUID
    name: str
    status: str
    workflow_config: Dict[str, Any]
    total_providers: int
    validated_providers: int
    failed_providers: int
    avg_confidence_score: Optional[float]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    estimated_completion: Optional[datetime]

    class Config:
        from_attributes = True