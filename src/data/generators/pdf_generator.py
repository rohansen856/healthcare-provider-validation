from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from PIL import Image as PILImage
import io
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional
import qrcode

from .provider_generator import ProviderDataGenerator

class PDFDocumentGenerator:
    """Generates realistic PDF documents containing provider information in various formats."""

    def __init__(self):
        self.provider_generator = ProviderDataGenerator()
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()

    def setup_custom_styles(self):
        """Set up custom paragraph styles for different document types."""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=16,
            spaceAfter=30,
            textColor=colors.darkblue
        ))

        self.styles.add(ParagraphStyle(
            name='Header',
            parent=self.styles['Heading1'],
            fontSize=12,
            spaceAfter=12,
            textColor=colors.black
        ))

        self.styles.add(ParagraphStyle(
            name='Subheader',
            parent=self.styles['Heading2'],
            fontSize=10,
            spaceAfter=6,
            textColor=colors.gray
        ))

        self.styles.add(ParagraphStyle(
            name='BodyText',
            parent=self.styles['Normal'],
            fontSize=9,
            spaceAfter=6
        ))

    def generate_provider_directory_page(self, providers: List[Dict[str, Any]]) -> List:
        """Generate a directory-style page with multiple providers."""
        story = []

        # Title
        title = Paragraph("Healthcare Provider Directory", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 0.2*inch))

        # Date header
        date_text = f"Directory Updated: {datetime.now().strftime('%B %d, %Y')}"
        date_para = Paragraph(date_text, self.styles['Subheader'])
        story.append(date_para)
        story.append(Spacer(1, 0.3*inch))

        # Provider entries
        for i, provider in enumerate(providers[:10]):  # Limit to 10 per page
            story.extend(self._create_directory_entry(provider, i + 1))
            if i < len(providers) - 1:
                story.append(Spacer(1, 0.2*inch))

        return story

    def _create_directory_entry(self, provider: Dict[str, Any], entry_number: int) -> List:
        """Create a single directory entry for a provider."""
        story = []

        # Provider name and number
        name = self._format_provider_name(provider)
        header_text = f"{entry_number}. {name}"
        if provider.get('organization_name'):
            header_text += f" - {provider['organization_name']}"

        header = Paragraph(header_text, self.styles['Header'])
        story.append(header)

        # Contact information
        contact_lines = []
        contact_lines.append(f"NPI: {provider['npi']}")

        # Address
        address = provider['address_line1']
        if provider.get('address_line2'):
            address += f", {provider['address_line2']}"
        address += f", {provider['city']}, {provider['state']} {provider['zip_code']}"
        contact_lines.append(f"Address: {address}")

        # Phone and email
        contact_lines.append(f"Phone: {provider['phone']}")
        contact_lines.append(f"Email: {provider['email']}")

        # Website
        if provider.get('website'):
            contact_lines.append(f"Website: {provider['website']}")

        # Specialties
        specialties_text = ", ".join(provider['specialties'])
        contact_lines.append(f"Specialties: {specialties_text}")

        # Insurance networks
        if provider.get('insurance_networks'):
            networks_text = ", ".join(provider['insurance_networks'][:5])  # Limit display
            if len(provider['insurance_networks']) > 5:
                networks_text += "..."
            contact_lines.append(f"Insurance Accepted: {networks_text}")

        # Create paragraph for contact info
        contact_text = "<br/>".join(contact_lines)
        contact_para = Paragraph(contact_text, self.styles['BodyText'])
        story.append(contact_para)

        return story

    def generate_license_verification_form(self, provider: Dict[str, Any]) -> List:
        """Generate a license verification form document."""
        story = []

        # Header
        title = Paragraph("Medical License Verification Form", self.styles['CustomTitle'])
        story.append(title)

        form_id = f"FORM-{random.randint(1000, 9999)}"
        subtitle = Paragraph(f"Form ID: {form_id} | Date: {datetime.now().strftime('%m/%d/%Y')}",
                            self.styles['Subheader'])
        story.append(subtitle)
        story.append(Spacer(1, 0.3*inch))

        # Provider information table
        provider_data = [
            ['Provider Information', ''],
            ['Full Name:', self._format_provider_name(provider)],
            ['NPI Number:', provider['npi']],
            ['Organization:', provider.get('organization_name', 'N/A')],
            ['Primary Specialty:', provider['specialties'][0] if provider['specialties'] else 'N/A'],
        ]

        provider_table = Table(provider_data, colWidths=[2*inch, 4*inch])
        provider_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (1, 0), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))

        story.append(provider_table)
        story.append(Spacer(1, 0.2*inch))

        # License information
        if provider.get('licenses'):
            license_header = Paragraph("License Information", self.styles['Header'])
            story.append(license_header)

            license_data = [['License Number', 'State', 'Type', 'Expiration Date', 'Status']]

            for license_info in provider['licenses']:
                license_data.append([
                    license_info['license_number'],
                    license_info['state'],
                    license_info['license_type'],
                    license_info['expiration_date'],
                    license_info['status'].upper()
                ])

            license_table = Table(license_data, colWidths=[1.2*inch, 0.8*inch, 1.5*inch, 1.2*inch, 0.8*inch])
            license_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))

            story.append(license_table)

        # Verification section
        story.append(Spacer(1, 0.3*inch))
        verification_header = Paragraph("Verification Status", self.styles['Header'])
        story.append(verification_header)

        verification_text = """
        <para>
        ☐ License verified through state medical board<br/>
        ☐ NPI verified through CMS registry<br/>
        ☐ Board certifications verified<br/>
        ☐ No disciplinary actions found<br/>
        ☐ All information current and accurate<br/>
        </para>
        <para><b>Verified by:</b> ________________________  <b>Date:</b> __________</para>
        <para><b>Signature:</b> _________________________________________________</para>
        """
        verification_para = Paragraph(verification_text, self.styles['BodyText'])
        story.append(verification_para)

        return story

    def generate_credentialing_application(self, provider: Dict[str, Any]) -> List:
        """Generate a credentialing application document."""
        story = []

        # Header with logo placeholder
        title = Paragraph("Provider Credentialing Application", self.styles['CustomTitle'])
        story.append(title)

        app_id = f"APP-{random.randint(10000, 99999)}"
        subtitle = Paragraph(f"Application ID: {app_id} | Submitted: {datetime.now().strftime('%B %d, %Y')}",
                            self.styles['Subheader'])
        story.append(subtitle)
        story.append(Spacer(1, 0.2*inch))

        # Personal Information Section
        personal_header = Paragraph("SECTION I: PERSONAL INFORMATION", self.styles['Header'])
        story.append(personal_header)

        personal_data = [
            ['Last Name:', provider.get('last_name', '')],
            ['First Name:', provider.get('first_name', '')],
            ['Middle Name:', provider.get('middle_name', '') if provider.get('middle_name') else ''],
            ['NPI Number:', provider['npi']],
            ['Email Address:', provider['email']],
            ['Phone Number:', provider['phone']],
        ]

        personal_table = self._create_form_table(personal_data)
        story.append(personal_table)
        story.append(Spacer(1, 0.15*inch))

        # Practice Information Section
        practice_header = Paragraph("SECTION II: PRACTICE INFORMATION", self.styles['Header'])
        story.append(practice_header)

        practice_data = [
            ['Organization Name:', provider.get('organization_name', 'N/A')],
            ['Practice Address:', provider['address_line1']],
            ['Address Line 2:', provider.get('address_line2', '')],
            ['City:', provider['city']],
            ['State:', provider['state']],
            ['ZIP Code:', provider['zip_code']],
            ['Website:', provider.get('website', 'N/A')],
        ]

        practice_table = self._create_form_table(practice_data)
        story.append(practice_table)
        story.append(Spacer(1, 0.15*inch))

        # Professional Information Section
        prof_header = Paragraph("SECTION III: PROFESSIONAL INFORMATION", self.styles['Header'])
        story.append(prof_header)

        specialties_text = "; ".join(provider['specialties'])
        networks_text = "; ".join(provider.get('insurance_networks', [])[:5])
        affiliations_text = "; ".join(provider.get('hospital_affiliations', [])[:3])

        prof_data = [
            ['Primary Specialty:', provider['specialties'][0] if provider['specialties'] else ''],
            ['Additional Specialties:', "; ".join(provider['specialties'][1:]) if len(provider['specialties']) > 1 else ''],
            ['Insurance Networks:', networks_text],
            ['Hospital Affiliations:', affiliations_text],
        ]

        prof_table = self._create_form_table(prof_data)
        story.append(prof_table)

        # Signature section
        story.append(Spacer(1, 0.3*inch))
        signature_text = """
        <para><b>APPLICANT CERTIFICATION</b></para>
        <para>I certify that the information provided in this application is true and complete to the best of my knowledge.</para>
        <para><br/></para>
        <para>Signature: _________________________________ Date: __________</para>
        <para><br/></para>
        <para>Print Name: _________________________________</para>
        """
        signature_para = Paragraph(signature_text, self.styles['BodyText'])
        story.append(signature_para)

        return story

    def _create_form_table(self, data: List[List[str]]) -> Table:
        """Create a standardized form table."""
        table = Table(data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        return table

    def generate_scanned_document_effect(self, provider: Dict[str, Any]) -> List:
        """Generate a document that simulates a scanned/photocopied effect with some degradation."""
        story = []

        # Simulate slightly skewed heading
        title_text = "PROVIDER  INFORMATION  RECORD"
        title = Paragraph(title_text, self.styles['CustomTitle'])
        story.append(title)

        # Add some "handwritten" notes
        handwritten_note = Paragraph(
            "<i>Updated: " + datetime.now().strftime('%m/%d/%Y') + " - JM</i>",
            self.styles['Subheader']
        )
        story.append(handwritten_note)
        story.append(Spacer(1, 0.2*inch))

        # Basic info with some "OCR errors"
        name = self._format_provider_name(provider)
        # Introduce some OCR-like character substitutions
        if random.random() < 0.3:
            name = name.replace('o', '0').replace('I', '1').replace('S', '5')

        info_lines = [
            f"Name: {name}",
            f"NP1: {provider['npi']}",  # Simulate OCR error
            f"Phone: {provider['phone']}",
            f"Email: {provider['email']}",
        ]

        # Add address with potential OCR issues
        address = provider['address_line1']
        if random.random() < 0.2:
            address = address.replace('Street', '5treet').replace('Avenue', 'Aven11e')

        info_lines.append(f"Address: {address}")
        info_lines.append(f"         {provider['city']}, {provider['state']} {provider['zip_code']}")

        # Specialties
        specialties = ", ".join(provider['specialties'])
        info_lines.append(f"Specialties: {specialties}")

        # Create paragraph with simulated scanning artifacts
        info_text = "<br/>".join(info_lines)
        info_para = Paragraph(info_text, self.styles['BodyText'])
        story.append(info_para)

        # Add some "stamps" or markings
        story.append(Spacer(1, 0.2*inch))
        stamp_text = "<para alignment='right'><b>[VERIFIED]</b> 03/15/2024</para>"
        stamp = Paragraph(stamp_text, self.styles['BodyText'])
        story.append(stamp)

        return story

    def _format_provider_name(self, provider: Dict[str, Any]) -> str:
        """Format provider name for display."""
        if provider.get('organization_name'):
            return provider['organization_name']

        parts = []
        if provider.get('first_name'):
            parts.append(provider['first_name'])
        if provider.get('middle_name'):
            parts.append(provider['middle_name'])
        if provider.get('last_name'):
            parts.append(provider['last_name'])

        return ' '.join(parts)

    def generate_pdf_document(self, document_type: str, providers: List[Dict[str, Any]],
                            filename: str) -> str:
        """Generate a PDF document of the specified type."""
        filepath = Path(f"data/synthetic/pdfs/{filename}")
        filepath.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )

        story = []

        if document_type == "directory":
            story.extend(self.generate_provider_directory_page(providers))
        elif document_type == "license_verification":
            for provider in providers[:5]:  # Limit for single document
                story.extend(self.generate_license_verification_form(provider))
                if provider != providers[-1]:
                    story.append(Spacer(1, 0.5*inch))
        elif document_type == "credentialing_application":
            story.extend(self.generate_credentialing_application(providers[0]))
        elif document_type == "scanned_record":
            for i, provider in enumerate(providers[:3]):  # Multiple records per page
                story.extend(self.generate_scanned_document_effect(provider))
                if i < min(len(providers), 3) - 1:
                    story.append(Spacer(1, 0.4*inch))

        doc.build(story)
        return str(filepath)

def generate_sample_pdfs(provider_count: int = 50) -> List[str]:
    """Generate sample PDF documents for testing."""
    generator = ProviderDataGenerator()
    pdf_generator = PDFDocumentGenerator()

    # Generate providers
    providers = generator.generate_provider_batch(provider_count, include_issues=True)

    generated_files = []

    # Generate different types of PDF documents
    pdf_types = [
        ("directory", "provider_directory.pdf", providers[:20]),
        ("license_verification", "license_verification_forms.pdf", providers[20:25]),
        ("credentialing_application", "credentialing_application.pdf", [providers[25]]),
        ("scanned_record", "scanned_provider_records.pdf", providers[26:29]),
    ]

    for doc_type, filename, provider_subset in pdf_types:
        try:
            filepath = pdf_generator.generate_pdf_document(doc_type, provider_subset, filename)
            generated_files.append(filepath)
            print(f"Generated {doc_type} PDF: {filepath}")
        except Exception as e:
            print(f"Error generating {doc_type} PDF: {e}")

    return generated_files

if __name__ == "__main__":
    # Generate sample PDFs
    generated_files = generate_sample_pdfs()
    print(f"\nGenerated {len(generated_files)} PDF files for testing document extraction.")