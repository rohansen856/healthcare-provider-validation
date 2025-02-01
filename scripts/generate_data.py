#!/usr/bin/env python3
"""
Script to generate synthetic provider data for the healthcare validation system.
This script creates realistic provider data, validation scenarios, and PDF documents.
"""

import sys
import os
import argparse
from pathlib import Path

# Add src directory to Python path
sys.path.append(str(Path(__file__).parent.parent))

from src.data.generators.provider_generator import (
    ProviderDataGenerator,
    ValidationScenarioGenerator,
    generate_complete_dataset
)
from src.data.generators.pdf_generator import generate_sample_pdfs
from src.core.config import settings

def generate_providers(count: int, output_format: str = 'json') -> str:
    """Generate provider data in specified format."""
    print(f"Generating {count} synthetic providers...")

    generator = ProviderDataGenerator()
    providers = generator.generate_provider_batch(count, include_issues=True)

    if output_format.lower() == 'csv':
        filepath = generator.save_to_csv(providers, f"providers_{count}.csv")
    else:
        filepath = generator.save_to_json(providers, f"providers_{count}.json")

    print(f"Generated {len(providers)} providers saved to: {filepath}")
    return filepath

def generate_validation_scenarios(count: int = 100) -> str:
    """Generate specific validation scenarios."""
    print(f"Generating {count} validation scenarios...")

    scenario_generator = ValidationScenarioGenerator()

    # Generate different types of scenarios
    contact_scenarios = scenario_generator.generate_contact_validation_scenarios(count // 2)
    credential_scenarios = scenario_generator.generate_credential_validation_scenarios(count // 2)

    scenarios = {
        "metadata": {
            "generated_at": "2024-01-01T00:00:00",
            "total_scenarios": len(contact_scenarios) + len(credential_scenarios),
            "description": "Synthetic validation scenarios for testing"
        },
        "contact_validation_scenarios": contact_scenarios,
        "credential_validation_scenarios": credential_scenarios
    }

    generator = ProviderDataGenerator()
    filepath = generator.save_to_json(scenarios, "validation_scenarios.json")

    print(f"Generated {len(contact_scenarios)} contact scenarios")
    print(f"Generated {len(credential_scenarios)} credential scenarios")
    print(f"Scenarios saved to: {filepath}")
    return filepath

def generate_pdf_documents(provider_count: int = 50) -> list:
    """Generate PDF documents with provider information."""
    print(f"Generating PDF documents with {provider_count} providers...")

    try:
        generated_files = generate_sample_pdfs(provider_count)
        print(f"Successfully generated {len(generated_files)} PDF files:")
        for filepath in generated_files:
            print(f"  - {filepath}")
        return generated_files
    except Exception as e:
        print(f"Error generating PDF documents: {e}")
        return []

def generate_complete_demo_dataset(count: int = 200) -> dict:
    """Generate complete dataset for demonstration."""
    print(f"Generating complete demo dataset with {count} providers...")

    dataset = generate_complete_dataset(count)

    # Save the complete dataset
    generator = ProviderDataGenerator()

    # Save main dataset in multiple formats
    json_path = generator.save_to_json(dataset["providers"], "demo_providers.json")
    csv_path = generator.save_to_csv(dataset["providers"], "demo_providers.csv")

    # Save complete dataset with metadata
    complete_path = generator.save_to_json(dataset, "complete_demo_dataset.json")

    # Generate PDF documents
    pdf_files = generate_sample_pdfs(50)

    results = {
        "main_dataset": {
            "json": json_path,
            "csv": csv_path,
            "complete": complete_path
        },
        "pdf_documents": pdf_files,
        "statistics": {
            "total_providers": len(dataset["providers"]),
            "contact_scenarios": len(dataset["validation_scenarios"]["contact_validation"]),
            "credential_scenarios": len(dataset["validation_scenarios"]["credential_validation"]),
            "pdf_files": len(pdf_files)
        }
    }

    print("\n" + "="*60)
    print("DEMO DATASET GENERATION COMPLETE")
    print("="*60)
    print(f"Total providers: {results['statistics']['total_providers']}")
    print(f"Contact validation scenarios: {results['statistics']['contact_scenarios']}")
    print(f"Credential validation scenarios: {results['statistics']['credential_scenarios']}")
    print(f"PDF documents: {results['statistics']['pdf_files']}")
    print("\nFiles generated:")
    print(f"  JSON dataset: {json_path}")
    print(f"  CSV dataset: {csv_path}")
    print(f"  Complete dataset: {complete_path}")
    for pdf_file in pdf_files:
        print(f"  PDF document: {pdf_file}")
    print("="*60)

    return results

def print_data_statistics(providers: list):
    """Print statistics about the generated data."""
    from collections import Counter

    print("\n" + "="*50)
    print("DATA STATISTICS")
    print("="*50)

    # State distribution
    states = [p["state"] for p in providers]
    state_counts = Counter(states)
    print(f"State distribution (top 10):")
    for state, count in state_counts.most_common(10):
        percentage = (count / len(providers)) * 100
        print(f"  {state}: {count} ({percentage:.1f}%)")

    # Specialty distribution
    specialties = [spec for p in providers for spec in p["specialties"]]
    specialty_counts = Counter(specialties)
    print(f"\nSpecialty distribution (top 10):")
    for specialty, count in specialty_counts.most_common(10):
        percentage = (count / len(specialties)) * 100
        print(f"  {specialty}: {count} ({percentage:.1f}%)")

    # Organization vs individual providers
    org_providers = len([p for p in providers if p.get("organization_name")])
    individual_providers = len(providers) - org_providers
    print(f"\nProvider types:")
    print(f"  Organizations: {org_providers} ({(org_providers/len(providers)*100):.1f}%)")
    print(f"  Individuals: {individual_providers} ({(individual_providers/len(providers)*100):.1f}%)")

    # Data quality issues
    issues = [p.get("_synthetic_issues", []) for p in providers if p.get("_synthetic_issues")]
    if issues:
        all_issues = [issue for issue_list in issues for issue in issue_list]
        issue_counts = Counter(all_issues)
        print(f"\nData quality issues introduced:")
        for issue, count in issue_counts.items():
            print(f"  {issue}: {count}")

    print("="*50)

def main():
    """Main function to handle command line arguments and execute data generation."""
    parser = argparse.ArgumentParser(description="Generate synthetic healthcare provider data")
    parser.add_argument("--count", "-c", type=int, default=settings.synthetic_data_count,
                       help=f"Number of providers to generate (default: {settings.synthetic_data_count})")
    parser.add_argument("--format", "-f", choices=['json', 'csv', 'both'], default='both',
                       help="Output format for provider data (default: both)")
    parser.add_argument("--scenarios", "-s", action='store_true',
                       help="Generate validation scenarios")
    parser.add_argument("--pdfs", "-p", action='store_true',
                       help="Generate PDF documents")
    parser.add_argument("--demo", "-d", action='store_true',
                       help="Generate complete demo dataset")
    parser.add_argument("--stats", action='store_true',
                       help="Print data statistics")
    parser.add_argument("--output-dir", "-o", type=str, default="data/synthetic",
                       help="Output directory for generated files")

    args = parser.parse_args()

    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        if args.demo:
            # Generate complete demo dataset
            results = generate_complete_demo_dataset(args.count)
            return

        providers = None

        # Generate provider data
        if args.format in ['json', 'both']:
            json_file = generate_providers(args.count, 'json')

        if args.format in ['csv', 'both']:
            csv_file = generate_providers(args.count, 'csv')

        # Load providers for statistics if needed
        if args.stats:
            generator = ProviderDataGenerator()
            providers = generator.generate_provider_batch(args.count, include_issues=True)

        # Generate validation scenarios
        if args.scenarios:
            generate_validation_scenarios(args.count)

        # Generate PDF documents
        if args.pdfs:
            generate_pdf_documents(min(args.count, 50))

        # Print statistics
        if args.stats and providers:
            print_data_statistics(providers)

        print(f"\nData generation complete! Files saved in: {output_dir}")

    except Exception as e:
        print(f"Error during data generation: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()