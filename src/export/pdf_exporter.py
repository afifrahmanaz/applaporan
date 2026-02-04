"""
PDF Exporter for SILAPOR application
Generates PDF reports using ReportLab
"""
import os
from typing import Dict, Any
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

from src.utils.constants import PDF_FORMAT, FORMAT_NAMES
from src.utils.helpers import get_output_path, ensure_directory


class PDFExporter:
    """Exports report data to PDF format"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        
        # Custom styles
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            alignment=TA_CENTER,
            spaceAfter=6
        )
        
        self.subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=self.styles['Normal'],
            fontSize=12,
            alignment=TA_CENTER,
            spaceAfter=20
        )
        
        self.normal_style = ParagraphStyle(
            'CustomNormal',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_LEFT
        )
        
        self.center_style = ParagraphStyle(
            'CustomCenter',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER
        )
        
        self.signature_style = ParagraphStyle(
            'Signature',
            parent=self.styles['Normal'],
            fontSize=11,
            alignment=TA_CENTER
        )
        
        # Colors
        self.header_color = colors.Color(
            PDF_FORMAT['header_color'][0]/255,
            PDF_FORMAT['header_color'][1]/255,
            PDF_FORMAT['header_color'][2]/255
        )
    
    def export_format(self, format_data: Dict[str, Any], bulan: str, tahun: int) -> str:
        """
        Export a single format to PDF file.
        
        Args:
            format_data: Dictionary containing format data from DataProcessor
            bulan: Month name
            tahun: Year
        
        Returns:
            Path to generated PDF file
        """
        # Generate filename
        output_path = get_output_path(tahun, bulan)
        format_num = format_data['format_number']
        format_name = FORMAT_NAMES.get(format_num, f'Format_{format_num}')
        filename = f"Format_{format_num}_{format_name}_{bulan}_{tahun}.pdf"
        filepath = os.path.join(output_path, filename)
        
        # Create document
        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=PDF_FORMAT['margins']['right'],
            leftMargin=PDF_FORMAT['margins']['left'],
            topMargin=PDF_FORMAT['margins']['top'],
            bottomMargin=PDF_FORMAT['margins']['bottom']
        )
        
        elements = []
        
        # Title
        elements.append(Paragraph(format_data['judul'], self.title_style))
        elements.append(Paragraph(format_data['subtitle'], self.subtitle_style))
        elements.append(Spacer(1, 20))
        
        # Build table data
        table_data = self._build_table_data(format_data)
        
        # Create table
        col_widths = self._get_column_widths(format_data['format_number'])
        table = Table(table_data, colWidths=col_widths)
        
        # Table style
        style = self._get_table_style(len(format_data['data']))
        table.setStyle(style)
        
        elements.append(table)
        elements.append(Spacer(1, 40))
        
        # Signature section
        signature_elements = self._create_signature_section(format_data, bulan, tahun)
        elements.extend(signature_elements)
        
        # Build PDF
        doc.build(elements)
        return filepath
    
    def _build_table_data(self, format_data: Dict) -> list:
        """Build table data from format data"""
        table_data = []
        
        # Header row
        table_data.append(format_data['columns'])
        
        # Data rows
        format_num = format_data['format_number']
        for row in format_data['data']:
            if format_num in [1, 2, 4]:
                table_data.append([
                    row.get('kategori', ''),
                    str(row.get('laki', 0)),
                    str(row.get('perempuan', 0)),
                    str(row.get('total', 0))
                ])
            elif format_num == 3:
                table_data.append([
                    row.get('jenis_kelamin', ''),
                    str(row.get('jumlah', 0))
                ])
            elif format_num == 5:
                table_data.append([
                    row.get('kategori', ''),
                    str(row.get('jumlah', 0))
                ])
        
        # Total row
        total = format_data['total']
        if format_num in [1, 2, 4]:
            table_data.append([
                'TOTAL',
                str(total.get('laki', 0)),
                str(total.get('perempuan', 0)),
                str(total.get('total', 0))
            ])
        elif format_num in [3, 5]:
            table_data.append([
                'TOTAL',
                str(total.get('total', 0))
            ])
        
        return table_data
    
    def _get_column_widths(self, format_num: int) -> list:
        """Get column widths based on format number"""
        if format_num in [1, 2, 4]:
            return [6*cm, 3*cm, 3*cm, 3*cm]
        elif format_num in [3, 5]:
            return [8*cm, 4*cm]
        return None
    
    def _get_table_style(self, data_rows: int) -> TableStyle:
        """Get table style"""
        last_row = data_rows + 1  # +1 for header
        
        return TableStyle([
            # Header style
            ('BACKGROUND', (0, 0), (-1, 0), self.header_color),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            
            # Data style
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),
            ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            
            # Total row style
            ('BACKGROUND', (0, last_row), (-1, last_row), colors.Color(0.9, 0.9, 0.9)),
            ('FONTNAME', (0, last_row), (-1, last_row), 'Helvetica-Bold'),
            
            # Borders
            ('BOX', (0, 0), (-1, -1), 1, colors.black),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            
            # Alternate row colors
            *self._get_alternate_row_colors(data_rows)
        ])
    
    def _get_alternate_row_colors(self, data_rows: int) -> list:
        """Get alternate row color commands"""
        commands = []
        for i in range(1, data_rows + 1):
            if i % 2 == 0:
                commands.append(
                    ('BACKGROUND', (0, i), (-1, i), colors.Color(0.95, 0.95, 1))
                )
        return commands
    
    def _create_signature_section(self, format_data: Dict, bulan: str, tahun: int) -> list:
        """Create signature section elements"""
        elements = []
        penandatangan = format_data.get('penandatangan')
        
        if not penandatangan:
            return elements
        
        # Right-aligned signature table
        current_date = datetime.now()
        date_str = f"Jakarta, {current_date.day} {bulan} {tahun}"
        
        jabatan = getattr(penandatangan, 'jabatan', '') or penandatangan.get('jabatan', '')
        nama = getattr(penandatangan, 'nama', '') or penandatangan.get('nama', '')
        nip = getattr(penandatangan, 'nip', '') or penandatangan.get('nip', '')
        
        signature_data = [
            [date_str],
            [jabatan],
            [''],
            [''],
            [''],
            [nama],
            [f"NIP. {nip}"]
        ]
        
        sig_table = Table(signature_data, colWidths=[8*cm])
        sig_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('FONTNAME', (0, 5), (0, 5), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        
        # Create a wrapper table to right-align the signature
        wrapper_data = [['', sig_table]]
        wrapper = Table(wrapper_data, colWidths=[7*cm, 8*cm])
        wrapper.setStyle(TableStyle([
            ('ALIGN', (1, 0), (1, 0), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        elements.append(wrapper)
        
        return elements
    
    def export_all_formats(self, all_formats: Dict[int, Dict], bulan: str, tahun: int) -> list:
        """
        Export all formats to PDF files.
        
        Args:
            all_formats: Dictionary of all format data (from DataProcessor.generate_all_formats())
            bulan: Month name
            tahun: Year
        
        Returns:
            List of generated file paths
        """
        filepaths = []
        for format_num, format_data in all_formats.items():
            filepath = self.export_format(format_data, bulan, tahun)
            filepaths.append(filepath)
        return filepaths
