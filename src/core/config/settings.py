from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List, Optional
import os

class Settings(BaseSettings):
    # Application Settings
    app_name: str = "Healthcare Provider Validation System"
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")

    # Database Configuration
    database_url: str = Field(env="DATABASE_URL")
    redis_url: str = Field(env="REDIS_URL")

    # Security Settings
    secret_key: str = Field(env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")

    # External API Configuration
    openai_api_key: str = Field(env="OPENAI_API_KEY")
    npi_registry_api_url: str = Field(
        default="https://npiregistry.cms.hhs.gov/api/",
        env="NPI_REGISTRY_API_URL"
    )
    google_maps_api_key: Optional[str] = Field(default=None, env="GOOGLE_MAPS_API_KEY")

    # Celery Configuration
    celery_broker_url: str = Field(env="CELERY_BROKER_URL")
    celery_result_backend: str = Field(env="CELERY_RESULT_BACKEND")

    # Web Scraping Configuration
    user_agent: str = Field(
        default="Mozilla/5.0 (Healthcare Provider Validator Bot)",
        env="USER_AGENT"
    )
    request_delay: float = Field(default=1.0, env="REQUEST_DELAY")
    max_retries: int = Field(default=3, env="MAX_RETRIES")
    request_timeout: int = Field(default=30, env="REQUEST_TIMEOUT")

    # Validation Configuration
    confidence_threshold: float = Field(default=0.7, env="CONFIDENCE_THRESHOLD")
    manual_review_threshold: float = Field(default=0.5, env="MANUAL_REVIEW_THRESHOLD")

    # Rate Limiting
    requests_per_minute: int = Field(default=60, env="REQUESTS_PER_MINUTE")
    burst_limit: int = Field(default=10, env="BURST_LIMIT")

    # Data Generation Settings
    synthetic_data_count: int = Field(default=200, env="SYNTHETIC_DATA_COUNT")

    # File Upload Settings
    max_file_size: int = Field(default=10 * 1024 * 1024, env="MAX_FILE_SIZE")  # 10MB
    allowed_extensions: List[str] = Field(
        default=["pdf", "csv", "xlsx", "json"],
        env="ALLOWED_EXTENSIONS"
    )

    # Monitoring Configuration
    prometheus_port: int = Field(default=8000, env="PROMETHEUS_PORT")

    class Config:
        env_file = ".env"
        case_sensitive = False

# Global settings instance
settings = Settings()

# Validation rules configuration
VALIDATION_RULES = {
    "npi": {
        "length": 10,
        "pattern": r"^\d{10}$",
        "luhn_check": True
    },
    "phone": {
        "pattern": r"^\+?1?[-.\s]?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}$",
        "formats": ["(XXX) XXX-XXXX", "XXX-XXX-XXXX", "+1-XXX-XXX-XXXX"]
    },
    "email": {
        "pattern": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    },
    "zip_code": {
        "pattern": r"^\d{5}(-\d{4})?$"
    },
    "state": {
        "length": 2,
        "uppercase": True
    }
}

# Medical specialties list
MEDICAL_SPECIALTIES = [
    "Internal Medicine",
    "Family Medicine",
    "Pediatrics",
    "Emergency Medicine",
    "Anesthesiology",
    "Radiology",
    "Pathology",
    "Psychiatry",
    "Neurology",
    "Cardiology",
    "Gastroenterology",
    "Pulmonology",
    "Endocrinology",
    "Rheumatology",
    "Oncology",
    "Hematology",
    "Nephrology",
    "Infectious Diseases",
    "Dermatology",
    "Ophthalmology",
    "Otolaryngology",
    "Orthopedic Surgery",
    "General Surgery",
    "Neurosurgery",
    "Plastic Surgery",
    "Urology",
    "Obstetrics and Gynecology",
    "Radiation Oncology",
    "Physical Medicine and Rehabilitation",
    "Allergy and Immunology"
]

# US States list
US_STATES = [
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
    "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
    "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
    "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
    "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"
]

# Insurance networks
INSURANCE_NETWORKS = [
    "Aetna",
    "Anthem",
    "Blue Cross Blue Shield",
    "Cigna",
    "Humana",
    "United Healthcare",
    "Kaiser Permanente",
    "Molina Healthcare",
    "Centene",
    "WellCare",
    "Medicare",
    "Medicaid"
]

# Common hospital chains
HOSPITAL_AFFILIATIONS = [
    "HCA Healthcare",
    "CommonSpirit Health",
    "Ascension",
    "Kaiser Foundation Hospitals",
    "NYU Langone Hospitals",
    "Cleveland Clinic",
    "Mayo Clinic",
    "Johns Hopkins Hospital",
    "Massachusetts General Hospital",
    "Cedars-Sinai Medical Center",
    "Houston Methodist",
    "Scripps Health",
    "Northwell Health",
    "Intermountain Healthcare",
    "Adventist Health System"
]

# Validation confidence score weights
CONFIDENCE_WEIGHTS = {
    "npi_registry": 0.4,
    "phone_validation": 0.2,
    "address_validation": 0.2,
    "website_validation": 0.1,
    "license_validation": 0.1
}

# External API endpoints
EXTERNAL_APIS = {
    "npi_registry": {
        "base_url": "https://npiregistry.cms.hhs.gov/api/",
        "rate_limit": 5,  # requests per second
        "timeout": 30
    },
    "google_maps": {
        "base_url": "https://maps.googleapis.com/maps/api/",
        "rate_limit": 50,  # requests per second
        "timeout": 10
    }
}

# Logging configuration
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        },
        "structured": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s",
        },
    },
    "handlers": {
        "default": {
            "formatter": "default",
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
        },
        "file": {
            "formatter": "structured",
            "class": "logging.FileHandler",
            "filename": "logs/application.log",
        },
    },
    "root": {
        "level": settings.log_level,
        "handlers": ["default", "file"],
    },
    "loggers": {
        "sqlalchemy.engine": {
            "level": "WARNING",
            "handlers": ["default"],
            "propagate": False,
        },
        "celery": {
            "level": "INFO",
            "handlers": ["default"],
            "propagate": False,
        },
    },
}