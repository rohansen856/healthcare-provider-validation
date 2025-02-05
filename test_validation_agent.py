#!/usr/bin/env python3
"""
Simple test script for the Data Validation Agent.
"""

import sys
import asyncio
from pathlib import Path

# Add src directory to Python path
sys.path.append(str(Path(__file__).parent))

async def test_validation_agent():
    """Test the Data Validation Agent with sample data."""
    try:
        from src.agents.validation.data_validation_agent import DataValidationAgent

        print("Testing Data Validation Agent...")
        print("="*50)

        # Create agent
        agent = DataValidationAgent()

        # Test data - mix of valid and invalid
        test_providers = [
            {
                "npi": "1234567893",  # Valid format, may not be in registry
                "first_name": "John",
                "last_name": "Doe",
                "phone": "+1-555-123-4567",
                "email": "john.doe@example.com",
                "address_line1": "123 Main Street",
                "city": "Anytown",
                "state": "CA",
                "zip_code": "12345",
                "website": "https://www.google.com"  # Should be accessible
            },
            {
                "npi": "invalid_npi",  # Invalid format
                "first_name": "Jane",
                "last_name": "Smith",
                "phone": "555-INVALID",  # Invalid format
                "email": "invalid-email",  # Invalid format
                "address_line1": "456 Test Ave",
                "city": "",  # Missing
                "state": "california",  # Wrong format
                "zip_code": "invalid",  # Invalid format
                "website": "not-a-url"  # Invalid format
            }
        ]

        # Test each provider
        for i, provider in enumerate(test_providers):
            print(f"\n{i+1}. Testing provider: {provider.get('first_name', '')} {provider.get('last_name', '')}")
            print("-" * 40)

            try:
                result = await agent.process(provider, f"test_task_{i+1}")

                print(f"   Status: {result.status}")
                print(f"   Confidence: {result.confidence_score:.2f}")
                print(f"   Processing time: {result.processing_time:.2f}s")

                if result.issues_found:
                    print(f"   Issues found: {len(result.issues_found)}")
                    for issue in result.issues_found[:3]:  # Show first 3 issues
                        print(f"     - {issue}")

                if result.sources_used:
                    print(f"   Sources used: {', '.join(result.sources_used)}")

                # Show detailed validation results
                print(f"   Detailed results:")
                for field, validation in result.data.items():
                    if isinstance(validation, dict):
                        valid = validation.get('valid', False)
                        confidence = validation.get('confidence', 0.0)
                        status = "✓" if valid else "✗"
                        print(f"     {status} {field}: valid={valid}, confidence={confidence:.2f}")

            except Exception as e:
                print(f"   ❌ Test failed: {e}")

        print("\n" + "="*50)
        print("✅ Data Validation Agent test completed")

        # Cleanup
        await agent.cleanup()

    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("This test requires additional dependencies:")
        print("pip install aiohttp phonenumbers")

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_validation_agent())