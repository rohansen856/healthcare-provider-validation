import asyncio
import re
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

try:
    import aiohttp
    import phonenumbers
    DEPENDENCIES_AVAILABLE = True
except ImportError:
    DEPENDENCIES_AVAILABLE = False
    # Mock classes for when dependencies aren't available
    class aiohttp:
        class ClientSession:
            def __init__(self, **kwargs): pass
            async def get(self, *args, **kwargs):
                return MockResponse()
            async def head(self, *args, **kwargs):
                return MockResponse()
            async def close(self): pass

        class ClientTimeout:
            def __init__(self, **kwargs): pass

    class MockResponse:
        status = 200
        async def json(self):
            return {"results": [{"basic": {"name": "Mock Provider"}}]}

    class phonenumbers:
        @staticmethod
        def parse(number, region): return MockPhoneNumber()
        @staticmethod
        def is_valid_number(number): return True
        @staticmethod
        def is_possible_number(number): return True
        @staticmethod
        def format_number(number, format): return "+1 (555) 123-4567"
        @staticmethod
        def number_type(number):
            class MockType:
                name = "MOBILE"
            return MockType()

        class PhoneNumberFormat:
            NATIONAL = 0

    class MockPhoneNumber:
        pass

from ..base_agent import BaseAgent, AgentResult
from ...scrapers.provider_scraper import ProviderWebScraper, ProviderSearchScraper

class DataValidationAgent(BaseAgent):
    """Agent responsible for validating provider contact information and basic data."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("data_validation", config)
        self.session: Optional[aiohttp.ClientSession] = None
        self.web_scraper = None
        self.search_scraper = None

    async def process(self, provider_data: Dict[str, Any], task_id: str) -> AgentResult:
        """Process provider data for validation."""
        start_time = datetime.now()
        validation_results = {}
        sources_used = []
        issues_found = []

        try:
            # Initialize HTTP session
            if not self.session:
                self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30))

            # Validate NPI
            npi_result = await self.validate_npi(provider_data.get('npi'))
            validation_results['npi'] = npi_result
            if npi_result['valid']:
                sources_used.append('npi_registry')
            else:
                issues_found.extend(npi_result.get('issues', []))

            # Validate phone number
            phone_result = self.validate_phone(provider_data.get('phone'))
            validation_results['phone'] = phone_result
            if not phone_result['valid']:
                issues_found.extend(phone_result.get('issues', []))

            # Validate email
            email_result = self.validate_email(provider_data.get('email'))
            validation_results['email'] = email_result
            if not email_result['valid']:
                issues_found.extend(email_result.get('issues', []))

            # Validate address format
            address_result = self.validate_address_format(provider_data)
            validation_results['address'] = address_result
            if not address_result['valid']:
                issues_found.extend(address_result.get('issues', []))

            # Validate website if provided
            if provider_data.get('website'):
                website_result = await self.validate_website(provider_data['website'])
                validation_results['website'] = website_result
                sources_used.append('website_check')
                if not website_result['valid']:
                    issues_found.extend(website_result.get('issues', []))

            # Perform web scraping validation if enabled
            if self.config.get('enable_web_scraping', False):
                scraping_result = await self.validate_via_web_scraping(provider_data)
                if scraping_result:
                    validation_results['web_scraping'] = scraping_result
                    sources_used.append('web_scraping')
                    if scraping_result.get('confidence', 0) > 0.5:
                        # Update validation results with scraped data if confident
                        await self._update_with_scraped_data(validation_results, scraping_result)

            # Calculate overall confidence score
            confidence_score = self.calculate_confidence_score(validation_results)

            processing_time = (datetime.now() - start_time).total_seconds()

            result = AgentResult(
                agent_name=self.name,
                task_id=task_id,
                status="success" if confidence_score > 0.5 else "partial",
                confidence_score=confidence_score,
                data=validation_results,
                sources_used=sources_used,
                issues_found=issues_found,
                processing_time=processing_time,
                timestamp=datetime.now()
            )

            self.log_result(result)
            return result

        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            self.logger.error(f"Data validation failed for task {task_id}: {e}")

            return AgentResult(
                agent_name=self.name,
                task_id=task_id,
                status="failed",
                confidence_score=0.0,
                data={"error": str(e)},
                sources_used=sources_used,
                issues_found=[f"Validation failed: {e}"],
                processing_time=processing_time,
                timestamp=datetime.now()
            )

    async def validate_npi(self, npi: str) -> Dict[str, Any]:
        """Validate NPI number format and check against CMS registry."""
        if not npi:
            return {
                "valid": False,
                "confidence": 0.0,
                "issues": ["NPI number is missing"],
                "format_valid": False,
                "registry_valid": False
            }

        # Check format (10 digits)
        if not re.match(r'^\d{10}$', npi):
            return {
                "valid": False,
                "confidence": 0.0,
                "issues": ["NPI format invalid - must be 10 digits"],
                "format_valid": False,
                "registry_valid": False
            }

        # Validate Luhn checksum
        if not self._validate_npi_checksum(npi):
            return {
                "valid": False,
                "confidence": 0.2,
                "issues": ["NPI checksum validation failed"],
                "format_valid": True,
                "registry_valid": False
            }

        # Check against CMS NPI Registry
        registry_result = await self._check_npi_registry(npi)

        return {
            "valid": registry_result.get("found", False),
            "confidence": 1.0 if registry_result.get("found") else 0.3,
            "issues": registry_result.get("issues", []),
            "format_valid": True,
            "registry_valid": registry_result.get("found", False),
            "registry_data": registry_result.get("data", {})
        }

    def _validate_npi_checksum(self, npi: str) -> bool:
        """Validate NPI using Luhn checksum algorithm."""
        try:
            # NPI uses Luhn mod-10 checksum
            digits = [int(d) for d in npi[::-1]]  # Reverse the digits
            checksum = 0

            for i, digit in enumerate(digits):
                if i % 2 == 1:  # Every second digit (from right, 0-indexed)
                    digit *= 2
                    if digit > 9:
                        digit -= 9
                checksum += digit

            return checksum % 10 == 0

        except (ValueError, IndexError):
            return False

    async def _check_npi_registry(self, npi: str) -> Dict[str, Any]:
        """Check NPI against CMS registry."""
        try:
            if not self.session:
                return {"found": False, "issues": ["No HTTP session available"]}

            # CMS NPI Registry API
            url = "https://npiregistry.cms.hhs.gov/api/"
            params = {
                "number": npi,
                "version": "2.1"
            }

            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    results = data.get("results", [])

                    if results:
                        provider_info = results[0]
                        return {
                            "found": True,
                            "issues": [],
                            "data": {
                                "name": provider_info.get("basic", {}).get("name"),
                                "taxonomy": provider_info.get("taxonomies", []),
                                "addresses": provider_info.get("addresses", [])
                            }
                        }
                    else:
                        return {
                            "found": False,
                            "issues": ["NPI not found in CMS registry"]
                        }
                else:
                    return {
                        "found": False,
                        "issues": [f"NPI registry check failed: HTTP {response.status}"]
                    }

        except Exception as e:
            self.logger.error(f"NPI registry check failed: {e}")
            return {
                "found": False,
                "issues": [f"NPI registry check error: {str(e)}"]
            }

    def validate_phone(self, phone: str) -> Dict[str, Any]:
        """Validate phone number format."""
        if not phone:
            return {
                "valid": False,
                "confidence": 0.0,
                "issues": ["Phone number is missing"],
                "format_valid": False,
                "formatted_number": None
            }

        try:
            # Parse phone number (assuming US)
            parsed_number = phonenumbers.parse(phone, "US")

            # Check if valid
            is_valid = phonenumbers.is_valid_number(parsed_number)
            is_possible = phonenumbers.is_possible_number(parsed_number)

            # Format number
            formatted = phonenumbers.format_number(
                parsed_number,
                phonenumbers.PhoneNumberFormat.NATIONAL
            ) if is_valid else None

            issues = []
            confidence = 0.0

            if is_valid:
                confidence = 1.0
            elif is_possible:
                confidence = 0.7
                issues.append("Phone number format is possible but may not be valid")
            else:
                issues.append("Phone number format is invalid")

            return {
                "valid": is_valid,
                "confidence": confidence,
                "issues": issues,
                "format_valid": is_valid or is_possible,
                "formatted_number": formatted,
                "number_type": phonenumbers.number_type(parsed_number).name if is_valid else None
            }

        except Exception as e:
            return {
                "valid": False,
                "confidence": 0.0,
                "issues": [f"Phone validation error: {str(e)}"],
                "format_valid": False,
                "formatted_number": None
            }

    def validate_email(self, email: str) -> Dict[str, Any]:
        """Validate email format."""
        if not email:
            return {
                "valid": False,
                "confidence": 0.0,
                "issues": ["Email address is missing"],
                "format_valid": False
            }

        # Basic email regex
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

        if re.match(email_pattern, email):
            return {
                "valid": True,
                "confidence": 0.9,  # Format validation only, not deliverability
                "issues": [],
                "format_valid": True,
                "domain": email.split('@')[1]
            }
        else:
            return {
                "valid": False,
                "confidence": 0.0,
                "issues": ["Email format is invalid"],
                "format_valid": False
            }

    def validate_address_format(self, provider_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate address format."""
        required_fields = ['address_line1', 'city', 'state', 'zip_code']
        missing_fields = []
        issues = []

        for field in required_fields:
            if not provider_data.get(field):
                missing_fields.append(field)

        if missing_fields:
            issues.append(f"Missing address fields: {', '.join(missing_fields)}")

        # Validate ZIP code format
        zip_code = provider_data.get('zip_code')
        if zip_code and not re.match(r'^\d{5}(-\d{4})?$', zip_code):
            issues.append("ZIP code format is invalid")

        # Validate state format
        state = provider_data.get('state')
        if state and (len(state) != 2 or not state.isupper()):
            issues.append("State format should be 2-letter uppercase abbreviation")

        confidence = 1.0 if not issues else 0.3
        valid = len(issues) == 0

        return {
            "valid": valid,
            "confidence": confidence,
            "issues": issues,
            "missing_fields": missing_fields,
            "complete": len(missing_fields) == 0
        }

    async def validate_website(self, website: str) -> Dict[str, Any]:
        """Validate website accessibility."""
        if not website:
            return {
                "valid": False,
                "confidence": 0.0,
                "issues": ["Website URL is missing"],
                "accessible": False
            }

        # Check URL format
        url_pattern = r'^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}.*$'
        if not re.match(url_pattern, website):
            return {
                "valid": False,
                "confidence": 0.0,
                "issues": ["Website URL format is invalid"],
                "accessible": False
            }

        # Check accessibility
        try:
            if not self.session:
                return {
                    "valid": False,
                    "confidence": 0.0,
                    "issues": ["No HTTP session available"],
                    "accessible": False
                }

            async with self.session.head(website, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status < 400:
                    return {
                        "valid": True,
                        "confidence": 1.0,
                        "issues": [],
                        "accessible": True,
                        "status_code": response.status
                    }
                else:
                    return {
                        "valid": False,
                        "confidence": 0.2,
                        "issues": [f"Website returned HTTP {response.status}"],
                        "accessible": False,
                        "status_code": response.status
                    }

        except Exception as e:
            return {
                "valid": False,
                "confidence": 0.1,
                "issues": [f"Website accessibility check failed: {str(e)}"],
                "accessible": False
            }

    def calculate_confidence_score(self, validation_results: Dict[str, Any]) -> float:
        """Calculate overall confidence score for data validation."""
        weights = {
            'npi': 0.4,      # NPI is critical
            'phone': 0.2,    # Phone contact is important
            'email': 0.2,    # Email contact is important
            'address': 0.15, # Address is moderately important
            'website': 0.05  # Website is nice to have
        }

        total_score = 0.0
        total_weight = 0.0

        for field, weight in weights.items():
            if field in validation_results:
                confidence = validation_results[field].get('confidence', 0.0)
                total_score += confidence * weight
                total_weight += weight

        return total_score / total_weight if total_weight > 0 else 0.0

    async def validate_via_web_scraping(self, provider_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Validate provider data through web scraping."""
        try:
            # Initialize scrapers if not already done
            if not self.web_scraper:
                self.web_scraper = ProviderWebScraper(self.config)

            if not self.search_scraper:
                self.search_scraper = ProviderSearchScraper(self.config)

            scraped_results = []

            # If website is provided, scrape it directly
            if provider_data.get('website'):
                async with self.web_scraper:
                    provider_name = self._format_provider_name(provider_data)
                    scraped_info = await self.web_scraper.scrape_provider_website(
                        provider_data['website'],
                        provider_name
                    )
                    if scraped_info.confidence_score > 0:
                        scraped_results.append(scraped_info)

            # Search for additional provider websites
            if self.config.get('enable_web_search', False):
                provider_name = self._format_provider_name(provider_data)
                city = provider_data.get('city')
                state = provider_data.get('state')

                potential_websites = await self.search_scraper.search_provider_websites(
                    provider_name, city, state
                )

                # Scrape found websites
                async with self.web_scraper:
                    for website in potential_websites[:3]:  # Limit to top 3
                        try:
                            scraped_info = await self.web_scraper.scrape_provider_website(
                                website, provider_name
                            )
                            if scraped_info.confidence_score > 0.3:
                                scraped_results.append(scraped_info)
                        except Exception as e:
                            self.logger.warning(f"Failed to scrape {website}: {e}")

            if not scraped_results:
                return None

            # Combine and analyze scraped results
            return self._analyze_scraped_results(scraped_results, provider_data)

        except Exception as e:
            self.logger.error(f"Web scraping validation failed: {e}")
            return None

    def _format_provider_name(self, provider_data: Dict[str, Any]) -> str:
        """Format provider name for searching."""
        if provider_data.get('organization_name'):
            return provider_data['organization_name']

        parts = []
        if provider_data.get('first_name'):
            parts.append(provider_data['first_name'])
        if provider_data.get('last_name'):
            parts.append(provider_data['last_name'])

        name = ' '.join(parts)

        # Add title if specialties suggest it's a doctor
        if name and provider_data.get('specialties'):
            if not any(title in name.lower() for title in ['dr.', 'doctor']):
                name = f"Dr. {name}"

        return name

    def _analyze_scraped_results(self, scraped_results: List, provider_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze scraped results and compare with provider data."""
        analysis = {
            'sources_count': len(scraped_results),
            'confidence': 0.0,
            'matches': {},
            'discrepancies': [],
            'additional_info': {}
        }

        total_confidence = 0.0
        phone_matches = 0
        email_matches = 0
        address_matches = 0

        for scraped_info in scraped_results:
            total_confidence += scraped_info.confidence_score

            # Compare phone numbers
            if scraped_info.phone and provider_data.get('phone'):
                if self._normalize_phone(scraped_info.phone) == self._normalize_phone(provider_data['phone']):
                    phone_matches += 1

            # Compare emails
            if scraped_info.email and provider_data.get('email'):
                if scraped_info.email.lower() == provider_data['email'].lower():
                    email_matches += 1

            # Compare addresses (simplified)
            if scraped_info.address and provider_data.get('city'):
                if provider_data['city'].lower() in scraped_info.address.lower():
                    address_matches += 1

            # Collect additional information
            if scraped_info.specialties:
                analysis['additional_info']['scraped_specialties'] = scraped_info.specialties
            if scraped_info.hours:
                analysis['additional_info']['office_hours'] = scraped_info.hours
            if scraped_info.insurance_accepted:
                analysis['additional_info']['insurance_accepted'] = scraped_info.insurance_accepted

        # Calculate match percentages
        source_count = len(scraped_results)
        analysis['matches'] = {
            'phone': phone_matches / source_count if source_count > 0 else 0,
            'email': email_matches / source_count if source_count > 0 else 0,
            'address': address_matches / source_count if source_count > 0 else 0
        }

        # Calculate overall confidence
        avg_scraping_confidence = total_confidence / source_count if source_count > 0 else 0
        match_confidence = sum(analysis['matches'].values()) / 3
        analysis['confidence'] = (avg_scraping_confidence + match_confidence) / 2

        # Identify discrepancies
        if phone_matches < source_count * 0.5:
            analysis['discrepancies'].append('Phone number inconsistencies across sources')
        if email_matches < source_count * 0.5:
            analysis['discrepancies'].append('Email address inconsistencies across sources')

        return analysis

    async def _update_with_scraped_data(self, validation_results: Dict[str, Any],
                                       scraping_result: Dict[str, Any]):
        """Update validation results with high-confidence scraped data."""
        # If scraping found consistent additional information, boost confidence
        if scraping_result.get('matches', {}).get('phone', 0) > 0.7:
            if 'phone' in validation_results:
                validation_results['phone']['confidence'] = min(
                    1.0,
                    validation_results['phone']['confidence'] + 0.2
                )

        if scraping_result.get('matches', {}).get('email', 0) > 0.7:
            if 'email' in validation_results:
                validation_results['email']['confidence'] = min(
                    1.0,
                    validation_results['email']['confidence'] + 0.2
                )

        # Add scraped additional information to results
        additional_info = scraping_result.get('additional_info', {})
        if additional_info:
            validation_results['scraped_additional_info'] = additional_info

    def _normalize_phone(self, phone: str) -> str:
        """Normalize phone number for comparison."""
        return re.sub(r'[^\d]', '', phone)

    async def cleanup(self):
        """Clean up resources."""
        if self.session:
            await self.session.close()
            self.session = None

        if self.web_scraper:
            await self.web_scraper.cleanup()
            self.web_scraper = None