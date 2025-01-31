import random
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from faker import Faker
import json
from pathlib import Path

from src.core.config.settings import (
    MEDICAL_SPECIALTIES,
    US_STATES,
    INSURANCE_NETWORKS,
    HOSPITAL_AFFILIATIONS,
    settings
)

class ProviderDataGenerator:
    """Generates realistic synthetic provider data for testing and demonstration."""

    def __init__(self, locale: str = 'en_US'):
        self.fake = Faker(locale)
        self.used_npis = set()

    def generate_npi(self) -> str:
        """Generate a valid 10-digit NPI number with Luhn checksum."""
        while True:
            # Generate 9 random digits
            base_digits = [random.randint(0, 9) for _ in range(9)]

            # Calculate Luhn checksum digit
            checksum = self._calculate_luhn_checksum(base_digits)

            # Create full NPI
            npi = ''.join(map(str, base_digits)) + str(checksum)

            if npi not in self.used_npis:
                self.used_npis.add(npi)
                return npi

    def _calculate_luhn_checksum(self, digits: List[int]) -> int:
        """Calculate Luhn checksum for NPI validation."""
        total = 0
        for i, digit in enumerate(reversed(digits)):
            if i % 2 == 0:  # Every other digit from right
                doubled = digit * 2
                total += doubled if doubled < 10 else doubled - 9
            else:
                total += digit
        return (10 - (total % 10)) % 10

    def generate_specialties(self, min_specialties: int = 1, max_specialties: int = 3) -> List[str]:
        """Generate realistic medical specialties for a provider."""
        num_specialties = random.randint(min_specialties, max_specialties)
        return random.sample(MEDICAL_SPECIALTIES, num_specialties)

    def generate_licenses(self, state: str) -> List[Dict[str, Any]]:
        """Generate medical licenses for a provider."""
        licenses = []

        # Primary state license (always present)
        primary_license = {
            "license_number": f"{state}{random.randint(10000, 99999)}",
            "state": state,
            "license_type": "Medical License",
            "expiration_date": self.fake.date_between(
                start_date=datetime.now() + timedelta(days=30),
                end_date=datetime.now() + timedelta(days=1095)
            ).isoformat(),
            "status": "active"
        }
        licenses.append(primary_license)

        # Possible additional state licenses (20% chance)
        if random.random() < 0.2:
            additional_states = random.sample([s for s in US_STATES if s != state],
                                            random.randint(1, 2))
            for add_state in additional_states:
                additional_license = {
                    "license_number": f"{add_state}{random.randint(10000, 99999)}",
                    "state": add_state,
                    "license_type": "Medical License",
                    "expiration_date": self.fake.date_between(
                        start_date=datetime.now() + timedelta(days=30),
                        end_date=datetime.now() + timedelta(days=1095)
                    ).isoformat(),
                    "status": "active"
                }
                licenses.append(additional_license)

        return licenses

    def generate_certifications(self, specialties: List[str]) -> List[Dict[str, Any]]:
        """Generate board certifications based on specialties."""
        certifications = []

        for specialty in specialties:
            # 80% chance of having board certification for each specialty
            if random.random() < 0.8:
                cert = {
                    "board_name": f"American Board of {specialty}",
                    "certification_number": f"CERT{random.randint(100000, 999999)}",
                    "expiration_date": self.fake.date_between(
                        start_date=datetime.now() + timedelta(days=365),
                        end_date=datetime.now() + timedelta(days=3650)
                    ).isoformat(),
                    "status": "active"
                }
                certifications.append(cert)

        return certifications

    def generate_insurance_networks(self) -> List[str]:
        """Generate insurance networks that the provider accepts."""
        num_networks = random.randint(3, 8)
        return random.sample(INSURANCE_NETWORKS, num_networks)

    def generate_hospital_affiliations(self) -> List[str]:
        """Generate hospital affiliations for the provider."""
        # 70% chance of having hospital affiliations
        if random.random() < 0.7:
            num_affiliations = random.randint(1, 3)
            return random.sample(HOSPITAL_AFFILIATIONS, num_affiliations)
        return []

    def introduce_data_quality_issues(self, provider_data: Dict[str, Any],
                                    issue_probability: float = 0.3) -> Dict[str, Any]:
        """Introduce realistic data quality issues for testing validation."""
        issues_introduced = []

        # Phone number issues (disconnected, wrong format)
        if random.random() < issue_probability * 0.4:
            if random.random() < 0.5:
                # Wrong format
                provider_data["phone"] = "555-INVALID"
                issues_introduced.append("invalid_phone_format")
            else:
                # Disconnected number
                provider_data["phone"] = "+1-555-000-0000"
                issues_introduced.append("disconnected_phone")

        # Address issues (moved practice, wrong ZIP)
        if random.random() < issue_probability * 0.3:
            if random.random() < 0.5:
                # Wrong ZIP code
                provider_data["zip_code"] = "00000"
                issues_introduced.append("invalid_zip_code")
            else:
                # Outdated address
                provider_data["address_line1"] = "123 Old Practice Drive"
                issues_introduced.append("outdated_address")

        # Email issues
        if random.random() < issue_probability * 0.2:
            provider_data["email"] = "invalid.email@nonexistent-domain.xyz"
            issues_introduced.append("invalid_email")

        # License expiration
        if random.random() < issue_probability * 0.1:
            for license_info in provider_data["licenses"]:
                license_info["expiration_date"] = (datetime.now() - timedelta(days=30)).isoformat()
                license_info["status"] = "expired"
            issues_introduced.append("expired_license")

        # Store issues for validation testing
        provider_data["_synthetic_issues"] = issues_introduced

        return provider_data

    def generate_single_provider(self, state: Optional[str] = None,
                                include_issues: bool = True) -> Dict[str, Any]:
        """Generate a single provider with complete information."""

        # Determine state
        if not state:
            state = random.choice(US_STATES)

        # Determine if individual or organization
        is_organization = random.random() < 0.3

        if is_organization:
            # Organization provider
            first_name = None
            last_name = None
            middle_name = None
            organization_name = self.fake.company() + " Medical Center"
        else:
            # Individual provider
            first_name = self.fake.first_name()
            last_name = self.fake.last_name()
            middle_name = self.fake.first_name() if random.random() < 0.3 else None
            organization_name = None

        specialties = self.generate_specialties()

        provider_data = {
            "id": str(uuid.uuid4()),
            "npi": self.generate_npi(),
            "first_name": first_name,
            "last_name": last_name,
            "middle_name": middle_name,
            "organization_name": organization_name,

            # Contact Information
            "phone": self.fake.phone_number(),
            "email": self.fake.email(),
            "website": f"https://www.{self.fake.domain_name()}" if random.random() < 0.6 else None,

            # Address
            "address_line1": self.fake.street_address(),
            "address_line2": self.fake.secondary_address() if random.random() < 0.3 else None,
            "city": self.fake.city(),
            "state": state,
            "zip_code": self.fake.zipcode(),

            # Professional Information
            "specialties": specialties,
            "licenses": self.generate_licenses(state),
            "certifications": self.generate_certifications(specialties),

            # Network Information
            "insurance_networks": self.generate_insurance_networks(),
            "hospital_affiliations": self.generate_hospital_affiliations(),

            # Validation Status
            "validation_status": "pending",
            "confidence_score": None,
            "last_validated": None,

            # Metadata
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "is_active": True
        }

        # Introduce data quality issues for some providers
        if include_issues and random.random() < 0.3:
            provider_data = self.introduce_data_quality_issues(provider_data)

        return provider_data

    def generate_provider_batch(self, count: int, state_distribution: Optional[Dict[str, float]] = None,
                               include_issues: bool = True) -> List[Dict[str, Any]]:
        """Generate a batch of providers with optional state distribution."""

        providers = []

        # Default state distribution (weighted by population)
        if not state_distribution:
            state_distribution = {
                "CA": 0.12, "TX": 0.09, "FL": 0.065, "NY": 0.06, "PA": 0.04,
                "IL": 0.038, "OH": 0.035, "GA": 0.032, "NC": 0.032, "MI": 0.03
            }
            # Fill remaining with equal distribution
            remaining_weight = 1.0 - sum(state_distribution.values())
            remaining_states = [s for s in US_STATES if s not in state_distribution]
            equal_weight = remaining_weight / len(remaining_states)
            for state in remaining_states:
                state_distribution[state] = equal_weight

        # Generate providers according to distribution
        state_counts = {}
        for state, prob in state_distribution.items():
            state_counts[state] = max(1, int(count * prob))

        # Adjust for exact count
        total_allocated = sum(state_counts.values())
        if total_allocated != count:
            diff = count - total_allocated
            # Add/subtract from largest state
            largest_state = max(state_counts.keys(), key=lambda k: state_counts[k])
            state_counts[largest_state] += diff

        # Generate providers for each state
        for state, state_count in state_counts.items():
            for _ in range(state_count):
                provider = self.generate_single_provider(state=state, include_issues=include_issues)
                providers.append(provider)

        return providers

    def save_to_json(self, providers: List[Dict[str, Any]], filename: str) -> str:
        """Save generated providers to JSON file."""
        filepath = Path(f"data/synthetic/{filename}")
        filepath.parent.mkdir(parents=True, exist_ok=True)

        with open(filepath, 'w') as f:
            json.dump(providers, f, indent=2, default=str)

        return str(filepath)

    def save_to_csv(self, providers: List[Dict[str, Any]], filename: str) -> str:
        """Save generated providers to CSV file."""
        import pandas as pd

        # Flatten the data for CSV format
        flattened_providers = []
        for provider in providers:
            flat_provider = provider.copy()

            # Flatten specialties
            flat_provider['specialties'] = '; '.join(provider['specialties'])

            # Flatten licenses
            licenses_str = []
            for license_info in provider['licenses']:
                license_str = f"{license_info['state']}-{license_info['license_number']} (exp: {license_info['expiration_date']})"
                licenses_str.append(license_str)
            flat_provider['licenses'] = '; '.join(licenses_str)

            # Flatten certifications
            if provider['certifications']:
                certs_str = []
                for cert in provider['certifications']:
                    cert_str = f"{cert['board_name']} (exp: {cert['expiration_date']})"
                    certs_str.append(cert_str)
                flat_provider['certifications'] = '; '.join(certs_str)
            else:
                flat_provider['certifications'] = ''

            # Flatten networks and affiliations
            flat_provider['insurance_networks'] = '; '.join(provider['insurance_networks'])
            flat_provider['hospital_affiliations'] = '; '.join(provider['hospital_affiliations'])

            flattened_providers.append(flat_provider)

        df = pd.DataFrame(flattened_providers)
        filepath = Path(f"data/synthetic/{filename}")
        filepath.parent.mkdir(parents=True, exist_ok=True)

        df.to_csv(filepath, index=False)
        return str(filepath)

class ValidationScenarioGenerator:
    """Generates specific validation scenarios for testing."""

    def __init__(self):
        self.provider_generator = ProviderDataGenerator()

    def generate_contact_validation_scenarios(self, count: int = 50) -> List[Dict[str, Any]]:
        """Generate providers with specific contact information issues."""
        scenarios = []

        for i in range(count):
            provider = self.provider_generator.generate_single_provider(include_issues=False)

            # Introduce specific contact issues
            if i % 5 == 0:
                # Disconnected phone
                provider["phone"] = "+1-555-000-0001"
                provider["_scenario"] = "disconnected_phone"
            elif i % 5 == 1:
                # Invalid email domain
                provider["email"] = f"test@invalid-domain-{i}.xyz"
                provider["_scenario"] = "invalid_email_domain"
            elif i % 5 == 2:
                # Moved practice (old address)
                provider["address_line1"] = f"{i} Old Practice Lane"
                provider["_scenario"] = "outdated_address"
            elif i % 5 == 3:
                # Website down
                provider["website"] = f"https://down-website-{i}.com"
                provider["_scenario"] = "website_unavailable"
            else:
                # Valid contact info (control group)
                provider["_scenario"] = "valid_contact_info"

            scenarios.append(provider)

        return scenarios

    def generate_credential_validation_scenarios(self, count: int = 30) -> List[Dict[str, Any]]:
        """Generate providers with specific credential issues."""
        scenarios = []

        for i in range(count):
            provider = self.provider_generator.generate_single_provider(include_issues=False)

            # Introduce specific credential issues
            if i % 3 == 0:
                # Expired license
                for license_info in provider["licenses"]:
                    license_info["expiration_date"] = "2023-01-01"
                    license_info["status"] = "expired"
                provider["_scenario"] = "expired_license"
            elif i % 3 == 1:
                # Invalid NPI (wrong checksum)
                provider["npi"] = "1234567890"  # Invalid checksum
                provider["_scenario"] = "invalid_npi"
            else:
                # Valid credentials (control group)
                provider["_scenario"] = "valid_credentials"

            scenarios.append(provider)

        return scenarios

def generate_complete_dataset(count: int = 200) -> Dict[str, Any]:
    """Generate a complete dataset for demonstration."""
    generator = ProviderDataGenerator()
    scenario_generator = ValidationScenarioGenerator()

    # Generate main provider dataset
    providers = generator.generate_provider_batch(count, include_issues=True)

    # Generate specific validation scenarios
    contact_scenarios = scenario_generator.generate_contact_validation_scenarios(50)
    credential_scenarios = scenario_generator.generate_credential_validation_scenarios(30)

    dataset = {
        "metadata": {
            "generated_at": datetime.now().isoformat(),
            "total_providers": len(providers),
            "contact_scenarios": len(contact_scenarios),
            "credential_scenarios": len(credential_scenarios),
            "generator_version": "1.0.0"
        },
        "providers": providers,
        "validation_scenarios": {
            "contact_validation": contact_scenarios,
            "credential_validation": credential_scenarios
        }
    }

    return dataset

if __name__ == "__main__":
    # Generate and save sample dataset
    dataset = generate_complete_dataset(settings.synthetic_data_count)

    generator = ProviderDataGenerator()

    # Save in multiple formats
    json_path = generator.save_to_json(dataset["providers"], "providers_dataset.json")
    csv_path = generator.save_to_csv(dataset["providers"], "providers_dataset.csv")

    # Save complete dataset with scenarios
    complete_path = generator.save_to_json(dataset, "complete_dataset.json")

    print(f"Generated {len(dataset['providers'])} providers")
    print(f"JSON dataset saved to: {json_path}")
    print(f"CSV dataset saved to: {csv_path}")
    print(f"Complete dataset saved to: {complete_path}")

    # Print sample statistics
    states = [p["state"] for p in dataset["providers"]]
    specialties = [spec for p in dataset["providers"] for spec in p["specialties"]]

    from collections import Counter
    print(f"\nState distribution: {Counter(states).most_common(10)}")
    print(f"Top specialties: {Counter(specialties).most_common(10)}")