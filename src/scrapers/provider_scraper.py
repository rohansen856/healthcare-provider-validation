import asyncio
import re
from typing import Dict, Any, List, Optional
from urllib.parse import urljoin, urlparse
import logging
from dataclasses import dataclass

try:
    import aiohttp
    from bs4 import BeautifulSoup
    SCRAPING_AVAILABLE = True
except ImportError:
    SCRAPING_AVAILABLE = False
    # Fallback mock classes
    class aiohttp:
        class ClientSession:
            def __init__(self, **kwargs): pass
            async def get(self, *args, **kwargs):
                return MockResponse()
            async def close(self): pass

        class ClientTimeout:
            def __init__(self, **kwargs): pass

    class BeautifulSoup:
        def __init__(self, *args, **kwargs): pass
        def find_all(self, *args, **kwargs): return []
        def find(self, *args, **kwargs): return None
        def get_text(self): return ""

    class MockResponse:
        status = 200
        async def text(self): return ""

@dataclass
class ScrapedProviderInfo:
    """Container for scraped provider information."""
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    specialties: List[str] = None
    website: Optional[str] = None
    hours: Optional[str] = None
    insurance_accepted: List[str] = None
    confidence_score: float = 0.0
    source_url: str = ""

    def __post_init__(self):
        if self.specialties is None:
            self.specialties = []
        if self.insurance_accepted is None:
            self.insurance_accepted = []

class ProviderWebScraper:
    """Web scraper for extracting provider information from websites."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.session: Optional[aiohttp.ClientSession] = None
        self.logger = logging.getLogger("scraper.provider")

        # Default configuration
        self.user_agent = self.config.get('user_agent',
                                        'Mozilla/5.0 (HealthcareBot/1.0)')
        self.request_delay = self.config.get('request_delay', 1.0)
        self.max_retries = self.config.get('max_retries', 3)
        self.timeout = self.config.get('timeout', 30)

    async def __aenter__(self):
        """Async context manager entry."""
        if SCRAPING_AVAILABLE:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.timeout),
                headers={'User-Agent': self.user_agent}
            )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.cleanup()

    async def cleanup(self):
        """Clean up resources."""
        if self.session:
            await self.session.close()
            self.session = None

    async def scrape_provider_website(self, url: str,
                                     provider_name: str = None) -> ScrapedProviderInfo:
        """Scrape provider information from a website."""
        if not SCRAPING_AVAILABLE:
            self.logger.warning("Web scraping dependencies not available")
            return ScrapedProviderInfo(
                source_url=url,
                confidence_score=0.0
            )

        try:
            # Validate URL
            if not self._is_valid_url(url):
                raise ValueError(f"Invalid URL: {url}")

            # Fetch webpage
            html_content = await self._fetch_page(url)
            if not html_content:
                return ScrapedProviderInfo(source_url=url, confidence_score=0.0)

            # Parse content
            soup = BeautifulSoup(html_content, 'html.parser')

            # Extract information
            scraped_info = ScrapedProviderInfo(source_url=url)

            # Extract contact information
            scraped_info.phone = self._extract_phone(soup)
            scraped_info.email = self._extract_email(soup)
            scraped_info.address = self._extract_address(soup)

            # Extract provider name if not provided
            if not provider_name:
                scraped_info.name = self._extract_provider_name(soup)
            else:
                scraped_info.name = provider_name

            # Extract specialties
            scraped_info.specialties = self._extract_specialties(soup)

            # Extract office hours
            scraped_info.hours = self._extract_hours(soup)

            # Extract insurance information
            scraped_info.insurance_accepted = self._extract_insurance(soup)

            # Calculate confidence score
            scraped_info.confidence_score = self._calculate_confidence(scraped_info)

            self.logger.info(f"Scraped website {url} with confidence {scraped_info.confidence_score:.2f}")
            return scraped_info

        except Exception as e:
            self.logger.error(f"Failed to scrape {url}: {e}")
            return ScrapedProviderInfo(
                source_url=url,
                confidence_score=0.0
            )

    async def _fetch_page(self, url: str) -> Optional[str]:
        """Fetch webpage content with retries."""
        if not self.session:
            return None

        for attempt in range(self.max_retries):
            try:
                # Add delay between requests
                if attempt > 0:
                    await asyncio.sleep(self.request_delay * attempt)

                async with self.session.get(url) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        self.logger.warning(f"HTTP {response.status} for {url}")

            except Exception as e:
                self.logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")

        return None

    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format."""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False

    def _extract_phone(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract phone number from webpage."""
        # Look for common phone patterns
        phone_patterns = [
            r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            r'\+?1[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        ]

        # Check common selectors for phone numbers
        phone_selectors = [
            'a[href^="tel:"]',
            '.phone', '.tel', '.telephone',
            '[itemprop="telephone"]',
            '.contact-phone', '.office-phone'
        ]

        # First, try structured data
        for selector in phone_selectors:
            elements = soup.find_all(selector)
            for element in elements:
                if element.get('href') and element['href'].startswith('tel:'):
                    phone = element['href'][4:]  # Remove 'tel:' prefix
                    return self._clean_phone(phone)
                text = element.get_text(strip=True)
                if text:
                    return self._clean_phone(text)

        # Then, search in all text content
        text_content = soup.get_text()
        for pattern in phone_patterns:
            matches = re.findall(pattern, text_content)
            if matches:
                return self._clean_phone(matches[0])

        return None

    def _extract_email(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract email address from webpage."""
        # Look for email links
        email_links = soup.find_all('a', href=re.compile(r'^mailto:'))
        if email_links:
            email = email_links[0]['href'][7:]  # Remove 'mailto:' prefix
            return email.split('?')[0]  # Remove query parameters

        # Look for email patterns in text
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        text_content = soup.get_text()
        matches = re.findall(email_pattern, text_content)

        if matches:
            # Filter out common non-provider emails
            filtered_emails = [
                email for email in matches
                if not any(domain in email.lower() for domain in
                          ['example.com', 'test.com', 'sample.com', 'placeholder'])
            ]
            return filtered_emails[0] if filtered_emails else matches[0]

        return None

    def _extract_address(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract address from webpage."""
        # Look for structured address data
        address_selectors = [
            '[itemprop="address"]',
            '.address', '.location', '.contact-address',
            '.office-address', '.practice-address'
        ]

        for selector in address_selectors:
            elements = soup.find_all(selector)
            for element in elements:
                address_text = element.get_text(strip=True)
                if address_text and len(address_text) > 10:
                    return address_text

        # Look for address patterns (Street + City, State ZIP)
        text_content = soup.get_text()
        # Simple address pattern - this could be more sophisticated
        address_pattern = r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Drive|Dr|Boulevard|Blvd|Road|Rd|Lane|Ln)[^,]*,\s*[A-Za-z\s]+,\s*[A-Z]{2}\s+\d{5}'

        matches = re.findall(address_pattern, text_content)
        return matches[0] if matches else None

    def _extract_provider_name(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract provider name from webpage."""
        # Look for doctor/provider name patterns
        name_selectors = [
            'h1', 'h2', '.doctor-name', '.provider-name',
            '.physician-name', '[itemprop="name"]'
        ]

        for selector in name_selectors:
            elements = soup.find_all(selector)
            for element in elements:
                text = element.get_text(strip=True)
                # Look for patterns like "Dr. John Smith" or "John Smith, MD"
                if any(title in text.lower() for title in ['dr.', 'doctor', 'md', 'do']):
                    return text

        # Look in title tag
        title = soup.find('title')
        if title:
            title_text = title.get_text()
            if any(title in title_text.lower() for title in ['dr.', 'doctor', 'md', 'do']):
                return title_text

        return None

    def _extract_specialties(self, soup: BeautifulSoup) -> List[str]:
        """Extract medical specialties from webpage."""
        specialty_keywords = [
            'cardiology', 'dermatology', 'neurology', 'oncology',
            'pediatrics', 'psychiatry', 'radiology', 'surgery',
            'internal medicine', 'family medicine', 'emergency medicine'
        ]

        specialties = []
        text_content = soup.get_text().lower()

        # Look for specialty selectors
        specialty_selectors = [
            '.specialty', '.specialties', '.services',
            '[itemprop="medicalSpecialty"]'
        ]

        for selector in specialty_selectors:
            elements = soup.find_all(selector)
            for element in elements:
                element_text = element.get_text().lower()
                for keyword in specialty_keywords:
                    if keyword in element_text and keyword not in [s.lower() for s in specialties]:
                        specialties.append(keyword.title())

        # Also search in general text content
        for keyword in specialty_keywords:
            if keyword in text_content and keyword not in [s.lower() for s in specialties]:
                specialties.append(keyword.title())

        return specialties[:5]  # Limit to top 5 specialties

    def _extract_hours(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract office hours from webpage."""
        hour_selectors = [
            '.hours', '.office-hours', '.business-hours',
            '.schedule', '[itemprop="openingHours"]'
        ]

        for selector in hour_selectors:
            element = soup.find(selector)
            if element:
                return element.get_text(strip=True)

        # Look for hour patterns in text
        text_content = soup.get_text()
        hour_patterns = [
            r'(?:Monday|Mon).*?(?:Friday|Fri).*?\d{1,2}:\d{2}.*?(?:AM|PM)',
            r'Hours:.*?(?:\d{1,2}:\d{2}.*?(?:AM|PM))'
        ]

        for pattern in hour_patterns:
            matches = re.search(pattern, text_content, re.IGNORECASE | re.DOTALL)
            if matches:
                return matches.group().strip()

        return None

    def _extract_insurance(self, soup: BeautifulSoup) -> List[str]:
        """Extract accepted insurance from webpage."""
        insurance_keywords = [
            'aetna', 'anthem', 'blue cross', 'cigna', 'humana',
            'united healthcare', 'kaiser', 'medicare', 'medicaid'
        ]

        insurance_plans = []
        text_content = soup.get_text().lower()

        # Look for insurance selectors
        insurance_selectors = [
            '.insurance', '.insurance-accepted', '.plans-accepted'
        ]

        for selector in insurance_selectors:
            elements = soup.find_all(selector)
            for element in elements:
                element_text = element.get_text().lower()
                for keyword in insurance_keywords:
                    if keyword in element_text and keyword not in [ins.lower() for ins in insurance_plans]:
                        insurance_plans.append(keyword.title())

        # Also search in general text if we found insurance section
        if 'insurance' in text_content:
            for keyword in insurance_keywords:
                if keyword in text_content and keyword not in [ins.lower() for ins in insurance_plans]:
                    insurance_plans.append(keyword.title())

        return insurance_plans[:10]  # Limit results

    def _clean_phone(self, phone: str) -> str:
        """Clean and format phone number."""
        # Remove all non-digit characters except +
        cleaned = re.sub(r'[^\d+]', '', phone)

        # Format as +1-XXX-XXX-XXXX if it's a 10-digit US number
        if len(cleaned) == 10:
            return f"+1-{cleaned[:3]}-{cleaned[3:6]}-{cleaned[6:]}"
        elif len(cleaned) == 11 and cleaned.startswith('1'):
            return f"+{cleaned[0]}-{cleaned[1:4]}-{cleaned[4:7]}-{cleaned[7:]}"

        return phone  # Return original if can't format

    def _calculate_confidence(self, scraped_info: ScrapedProviderInfo) -> float:
        """Calculate confidence score based on extracted information."""
        score = 0.0
        max_score = 0.0

        # Phone number
        if scraped_info.phone:
            score += 0.3
        max_score += 0.3

        # Email
        if scraped_info.email:
            score += 0.2
        max_score += 0.2

        # Address
        if scraped_info.address:
            score += 0.2
        max_score += 0.2

        # Name
        if scraped_info.name:
            score += 0.1
        max_score += 0.1

        # Specialties
        if scraped_info.specialties:
            score += 0.1
        max_score += 0.1

        # Hours
        if scraped_info.hours:
            score += 0.05
        max_score += 0.05

        # Insurance
        if scraped_info.insurance_accepted:
            score += 0.05
        max_score += 0.05

        return score / max_score if max_score > 0 else 0.0

# Google search functionality for finding provider websites
class ProviderSearchScraper:
    """Scraper for finding provider websites through search engines."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.session: Optional[aiohttp.ClientSession] = None
        self.logger = logging.getLogger("scraper.search")

    async def search_provider_websites(self, provider_name: str,
                                     city: str = None,
                                     state: str = None) -> List[str]:
        """Search for provider websites."""
        if not SCRAPING_AVAILABLE:
            self.logger.warning("Search dependencies not available")
            return []

        try:
            # Construct search query
            query_parts = [provider_name]
            if city:
                query_parts.append(city)
            if state:
                query_parts.append(state)
            query_parts.append("doctor")

            search_query = " ".join(query_parts)

            # Note: This is a simplified example. In production, you would:
            # 1. Use proper search APIs (Google Custom Search, Bing, etc.)
            # 2. Implement proper rate limiting
            # 3. Handle pagination
            # 4. Filter results more sophisticated

            # For demo purposes, return some mock results
            mock_results = [
                f"https://www.example-medical-center.com/doctors/{provider_name.lower().replace(' ', '-')}",
                f"https://www.healthcare-directory.com/{provider_name.lower().replace(' ', '-')}",
                f"https://www.{provider_name.lower().replace(' ', '').replace('.', '')}.com"
            ]

            self.logger.info(f"Found {len(mock_results)} potential websites for {provider_name}")
            return mock_results[:3]  # Return top 3 results

        except Exception as e:
            self.logger.error(f"Provider search failed: {e}")
            return []