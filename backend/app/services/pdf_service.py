import os
import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from app.core.config import settings

class PDFService:
    @staticmethod
    def generate_certificate_pdf(
        certificate_number: str,
        verification_token: str,
        instrument_number: str,
        manufacturer: str,
        model: str,
        capacity: float,
        verification_scale_interval: float,
        accuracy_class: str,
        organization_name: str,
        issue_date: datetime.datetime,
        expiry_date: datetime.datetime,
        qr_image_path: str
    ) -> str:
        """
        Generate legal metrology digital verification certificate PDF.
        """
        filename = f"cert_{certificate_number}.pdf"
        filepath = os.path.join(settings.STORAGE_DIR, "certificates", filename)

        doc = SimpleDocTemplate(
            filepath,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )

        styles = getSampleStyleSheet()
        
        # Custom Styles
        title_style = ParagraphStyle(
            'CertTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=20,
            textColor=colors.HexColor('#0f172a'),
            alignment=1,
            spaceAfter=6
        )
        
        subtitle_style = ParagraphStyle(
            'CertSubtitle',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=12,
            textColor=colors.HexColor('#0284c7'),
            alignment=1,
            spaceAfter=15
        )

        label_style = ParagraphStyle(
            'CertLabel',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=10,
            textColor=colors.HexColor('#334155')
        )
        
        val_style = ParagraphStyle(
            'CertVal',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=10,
            textColor=colors.HexColor('#0f172a')
        )

        elements = []

        # Header Title
        elements.append(Paragraph("GOVERNMENT LEGAL METROLOGY DEPARTMENT", title_style))
        elements.append(Paragraph("DIGITAL CERTIFICATE OF VERIFICATION (OIML R-76)", subtitle_style))
        elements.append(Spacer(1, 10))

        # Certificate Details Box
        cert_data = [
            [Paragraph("Certificate Number:", label_style), Paragraph(certificate_number, val_style)],
            [Paragraph("Verification Status:", label_style), Paragraph("<font color='#059669'><b>VERIFIED & ACTIVE</b></font>", val_style)],
            [Paragraph("Date of Issue:", label_style), Paragraph(issue_date.strftime("%d %B %Y"), val_style)],
            [Paragraph("Valid Until:", label_style), Paragraph(expiry_date.strftime("%d %B %Y"), val_style)],
        ]
        
        cert_table = Table(cert_data, colWidths=[150, 350])
        cert_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#cbd5e1')),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
            ('PADDING', (0,0), (-1,-1), 8),
        ]))
        elements.append(cert_table)
        elements.append(Spacer(1, 15))

        # Instrument Specifications Title
        elements.append(Paragraph("<b>INSTRUMENT SPECIFICATIONS</b>", label_style))
        elements.append(Spacer(1, 5))

        spec_data = [
            [Paragraph("Owner / Organization:", label_style), Paragraph(organization_name, val_style)],
            [Paragraph("Instrument Reg No:", label_style), Paragraph(instrument_number, val_style)],
            [Paragraph("Instrument Type:", label_style), Paragraph("Non-Automatic Weighing Instrument (NAWI)", val_style)],
            [Paragraph("Manufacturer & Model:", label_style), Paragraph(f"{manufacturer} ({model})", val_style)],
            [Paragraph("Accuracy Class:", label_style), Paragraph(f"Class {accuracy_class}", val_style)],
            [Paragraph("Max Capacity (Max):", label_style), Paragraph(f"{capacity} kg", val_style)],
            [Paragraph("Verification Scale Interval (e):", label_style), Paragraph(f"{verification_scale_interval * 1000:.1f} g ({verification_scale_interval} kg)", val_style)],
            [Paragraph("Compliance Standard:", label_style), Paragraph("OIML R 76-1:2006 (Metrological & Technical)", val_style)],
        ]

        spec_table = Table(spec_data, colWidths=[180, 320])
        spec_table.setStyle(TableStyle([
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#0284c7')),
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#f0f9ff')),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#bae6fd')),
            ('PADDING', (0,0), (-1,-1), 6),
        ]))
        elements.append(spec_table)
        elements.append(Spacer(1, 20))

        # QR Code & Verification Note
        if os.path.exists(qr_image_path):
            qr_img = RLImage(qr_image_path, width=110, height=110)
            verify_text = Paragraph(
                f"<b>SCAN QR FOR LIVE PUBLIC VERIFICATION</b><br/>"
                f"<font size=8 color='#475569'>Token: {verification_token}<br/>"
                f"Scan with any mobile camera to verify digital signature and current certificate status on the official portal.</font>",
                val_style
            )
            qr_table = Table([[qr_img, verify_text]], colWidths=[120, 380])
            qr_table.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
                ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#e2e8f0')),
                ('PADDING', (0,0), (-1,-1), 10),
            ]))
            elements.append(qr_table)

        doc.build(elements)
        return filepath
