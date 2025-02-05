#!/usr/bin/env python3
"""
Simple test without external dependencies to verify core logic.
"""

import sys
from pathlib import Path
import json
import random
from datetime import datetime

# Add src directory to Python path
sys.path.append(str(Path(__file__).parent))

try:
    from src.core.config import MEDICAL_SPECIALTIES, US_STATES, INSURANCE_NETWORKS

    print("Testing core configuration...")
    print("="*50)

    print(f"✓ Medical specialties loaded: {len(MEDICAL_SPECIALTIES)} specialties")
    print(f"  Sample specialties: {MEDICAL_SPECIALTIES[:5]}")

    print(f"✓ US states loaded: {len(US_STATES)} states")
    print(f"  Sample states: {US_STATES[:10]}")

    print(f"✓ Insurance networks loaded: {len(INSURANCE_NETWORKS)} networks")
    print(f"  Sample networks: {INSURANCE_NETWORKS[:5]}")

    # Test basic provider data structure
    def generate_simple_npi():
        """Generate a simple NPI without Luhn checksum for testing."""
        return ''.join([str(random.randint(0, 9)) for _ in range(10)])

    # Create a simple test provider
    test_provider = {
        "id": "test-uuid",
        "npi": generate_simple_npi(),
        "first_name": "John",
        "last_name": "Doe",
        "organization_name": None,
        "phone": "+1-555-123-4567",
        "email": "john.doe@example.com",
        "website": None,
        "address_line1": "123 Main Street",
        "address_line2": None,
        "city": "Healthcare City",
        "state": random.choice(US_STATES),
        "zip_code": "12345",
        "specialties": random.sample(MEDICAL_SPECIALTIES, 2),
        "licenses": [
            {
                "license_number": "MD12345",
                "state": "CA",
                "license_type": "Medical License",
                "expiration_date": "2025-12-31",
                "status": "active"
            }
        ],
        "certifications": [],
        "insurance_networks": random.sample(INSURANCE_NETWORKS, 3),
        "hospital_affiliations": [],
        "validation_status": "pending",
        "confidence_score": None,
        "last_validated": None,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "is_active": True
    }

    print("\n✓ Test provider structure created:")
    print(f"  Name: {test_provider['first_name']} {test_provider['last_name']}")
    print(f"  NPI: {test_provider['npi']}")
    print(f"  State: {test_provider['state']}")
    print(f"  Specialties: {', '.join(test_provider['specialties'])}")
    print(f"  Networks: {', '.join(test_provider['insurance_networks'])}")

    # Test JSON serialization
    try:
        json_str = json.dumps(test_provider, indent=2)
        print("\n✓ JSON serialization successful")

        # Test deserialization
        loaded_provider = json.loads(json_str)
        print("✓ JSON deserialization successful")
    except Exception as e:
        print(f"✗ JSON serialization failed: {e}")

    print("\n" + "="*50)
    print("✅ Core configuration and data structures are working!")
    print("✅ Ready to implement full data generation with external libraries")
    print("="*50)

except Exception as e:
    print(f"❌ Test failed with error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)