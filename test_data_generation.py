#!/usr/bin/env python3
"""
Simple test script to verify the data generation system works correctly.
"""

import sys
from pathlib import Path
import json

# Add src directory to Python path
sys.path.append(str(Path(__file__).parent))

try:
    from src.data.generators.provider_generator import ProviderDataGenerator, ValidationScenarioGenerator
    from src.core.config import settings

    print("Testing synthetic data generation system...")
    print("="*50)

    # Test basic provider generation
    print("1. Testing basic provider generation...")
    generator = ProviderDataGenerator()

    # Generate a single provider
    single_provider = generator.generate_single_provider(state="CA", include_issues=False)
    print(f"   ✓ Generated single provider: {single_provider['first_name']} {single_provider['last_name']}")
    print(f"   ✓ NPI: {single_provider['npi']}")
    print(f"   ✓ Specialties: {', '.join(single_provider['specialties'])}")

    # Test batch generation
    print("\n2. Testing batch provider generation...")
    providers = generator.generate_provider_batch(10, include_issues=True)
    print(f"   ✓ Generated {len(providers)} providers")

    # Check data quality
    providers_with_issues = [p for p in providers if p.get('_synthetic_issues')]
    print(f"   ✓ {len(providers_with_issues)} providers have synthetic data quality issues")

    # Test validation scenarios
    print("\n3. Testing validation scenario generation...")
    scenario_generator = ValidationScenarioGenerator()

    contact_scenarios = scenario_generator.generate_contact_validation_scenarios(5)
    print(f"   ✓ Generated {len(contact_scenarios)} contact validation scenarios")

    credential_scenarios = scenario_generator.generate_credential_validation_scenarios(3)
    print(f"   ✓ Generated {len(credential_scenarios)} credential validation scenarios")

    # Test data saving
    print("\n4. Testing data saving...")

    # Create test data directory
    test_dir = Path("data/test")
    test_dir.mkdir(parents=True, exist_ok=True)

    # Test JSON saving
    json_path = generator.save_to_json(providers[:5], "test_providers.json")
    print(f"   ✓ Saved JSON file: {json_path}")

    # Verify JSON content
    with open(json_path, 'r') as f:
        loaded_data = json.load(f)
    print(f"   ✓ Verified JSON file contains {len(loaded_data)} providers")

    # Test CSV saving
    try:
        csv_path = generator.save_to_csv(providers[:5], "test_providers.csv")
        print(f"   ✓ Saved CSV file: {csv_path}")
    except ImportError:
        print("   ⚠ CSV saving requires pandas (not installed)")

    print("\n" + "="*50)
    print("✅ All tests passed! Data generation system is working correctly.")
    print("="*50)

    # Print sample provider for verification
    sample = providers[0]
    print(f"\nSample provider data:")
    print(f"  Name: {sample.get('first_name', '')} {sample.get('last_name', '')}")
    print(f"  Organization: {sample.get('organization_name', 'N/A')}")
    print(f"  NPI: {sample['npi']}")
    print(f"  Phone: {sample['phone']}")
    print(f"  Email: {sample['email']}")
    print(f"  Address: {sample['address_line1']}, {sample['city']}, {sample['state']}")
    print(f"  Specialties: {', '.join(sample['specialties'])}")
    print(f"  Issues: {sample.get('_synthetic_issues', 'None')}")

except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all dependencies are installed:")
    print("pip install faker")
    sys.exit(1)

except Exception as e:
    print(f"❌ Test failed with error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)