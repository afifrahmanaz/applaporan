"""
Excel Exporter for SILAPOR application
Generates Excel reports using openpyxl
"""
import os
from typing import Dict, Any
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter

from src.utils.constants import EXCEL_FORMAT, FORMAT_NAMES
from src.utils.helpers import get_output_path, ensure_directory


class ExcelExporter:
    """Exports report data to Excel format"""
    
    def __init__(self):
        self.thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        self.header_font = Font(
            name=EXCEL_FORMAT['header']['font_name'],
            size=EXCEL_FORMAT['header']['font_size'],
            bold=EXCEL_FORMAT['header']['font_bold'],
            color=EXCEL_FORMAT['header']['text_color']
        )
        
        self.header_fill = PatternFill(
            start_color=EXCEL_FORMAT['header']['fill_color'],
            end_color=EXCEL_FORMAT['header']['fill_color'],
            fill_type='solid'
        )
        
        self.data_font = Font(
            name=EXCEL_FORMAT['data']['font_name'],
            size=EXCEL_FORMAT['data']['font_size']
        )
        
        self.total_font = Font(
            name=EXCEL_FORMAT['total_row']['font_name'],
            size=EXCEL_FORMAT['total_row']['font_size'],
            bold=EXCEL_FORMAT['total_row']['font_bold']
        )
        
        self.total_fill = PatternFill(
            start_color=EXCEL_FORMAT['total_row']['fill_color'],
            end_color=EXCEL_FORMAT['total_row']['fill_color'],
            fill_type='solid'
        )
        
        self.center_align = Alignment(horizontal='center', vertical='center')
        self.left_align = Alignment(horizontal='left', vertical='center')
    
    def export_format(self, format_data: Dict[str, Any], bulan: str, tahun: int) -> str:
        """
        Export a single format to Excel file.
        
        Args:
            format_data: Dictionary containing format data from DataProcessor
            bulan: Month name
            tahun: Year
        
        Returns:
            Path to generated Excel file
        """
        wb = Workbook()
        ws = wb.active
        ws.title = "Data Utama"
        
        # Set column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        
        current_row = 1
        
        # Title
        ws.merge_cells(f'A{current_row}:D{current_row}')
        title_cell = ws.cell(row=current_row, column=1, value=format_data['judul'])
        title_cell.font = Font(name='Arial', size=16, bold=True)
        title_cell.alignment = self.center_align
        current_row += 1
        
        # Subtitle
        ws.merge_cells(f'A{current_row}:D{current_row}')
        subtitle_cell = ws.cell(row=current_row, column=1, value=format_data['subtitle'])
        subtitle_cell.font = Font(name='Arial', size=12)
        subtitle_cell.alignment = self.center_align
        current_row += 2
        
        # Headers
        columns = format_data['columns']
        for col_idx, col_name in enumerate(columns, 1):
            cell = ws.cell(row=current_row, column=col_idx, value=col_name)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.alignment = self.center_align
            cell.border = self.thin_border
        current_row += 1
        
        # Data rows
        data = format_data['data']
        for row_data in data:
            col_idx = 1
            for key in self._get_data_keys(format_data['format_number']):
                value = row_data.get(key, '')
                cell = ws.cell(row=current_row, column=col_idx, value=value)
                cell.font = self.data_font
                cell.alignment = self.center_align if col_idx > 1 else self.left_align
                cell.border = self.thin_border
                col_idx += 1
            current_row += 1
        
        # Total row
        total = format_data['total']
        total_cell = ws.cell(row=current_row, column=1, value='TOTAL')
        total_cell.font = self.total_font
        total_cell.fill = self.total_fill
        total_cell.alignment = self.left_align
        total_cell.border = self.thin_border
        
        total_keys = self._get_total_keys(format_data['format_number'])
        for col_idx, key in enumerate(total_keys, 2):
            value = total.get(key, '')
            cell = ws.cell(row=current_row, column=col_idx, value=value)
            cell.font = self.total_font
            cell.fill = self.total_fill
            cell.alignment = self.center_align
            cell.border = self.thin_border
        current_row += 3
        
        # Signature section
        current_row = self._add_signature_section(ws, format_data, current_row, bulan, tahun)
        
        # Generate filename and save
        output_path = get_output_path(tahun, bulan)
        format_num = format_data['format_number']
        format_name = FORMAT_NAMES.get(format_num, f'Format_{format_num}')
        filename = f"Format_{format_num}_{format_name}_{bulan}_{tahun}.xlsx"
        filepath = os.path.join(output_path, filename)
        
        wb.save(filepath)
        return filepath
    
    def _get_data_keys(self, format_num: int) -> list:
        """Get the data keys based on format number"""
        if format_num in [1, 2, 4]:
            return ['kategori', 'laki', 'perempuan', 'total']
        elif format_num == 3:
            return ['jenis_kelamin', 'jumlah']
        elif format_num == 5:
            return ['kategori', 'jumlah']
        return []
    
    def _get_total_keys(self, format_num: int) -> list:
        """Get the total keys based on format number"""
        if format_num in [1, 2, 4]:
            return ['laki', 'perempuan', 'total']
        elif format_num in [3, 5]:
            return ['total']
        return []
    
    def _add_signature_section(self, ws, format_data: Dict, start_row: int, 
                               bulan: str, tahun: int) -> int:
        """Add signature section to worksheet"""
        penandatangan = format_data.get('penandatangan')
        if not penandatangan:
            return start_row
        
        # Date and place
        from datetime import datetime
        current_date = datetime.now()
        date_str = f"Jakarta, {current_date.day} {bulan} {tahun}"
        
        ws.cell(row=start_row, column=3, value=date_str).alignment = self.center_align
        ws.cell(row=start_row, column=3).font = Font(name='Arial', size=11)
        start_row += 1
        
        # Jabatan
        jabatan = getattr(penandatangan, 'jabatan', '') or penandatangan.get('jabatan', '')
        ws.cell(row=start_row, column=3, value=jabatan).alignment = self.center_align
        ws.cell(row=start_row, column=3).font = Font(name='Arial', size=11)
        start_row += 4  # Space for signature
        
        # Nama
        nama = getattr(penandatangan, 'nama', '') or penandatangan.get('nama', '')
        ws.cell(row=start_row, column=3, value=nama).alignment = self.center_align
        ws.cell(row=start_row, column=3).font = Font(name='Arial', size=11, bold=True, underline='single')
        start_row += 1
        
        # NIP
        nip = getattr(penandatangan, 'nip', '') or penandatangan.get('nip', '')
        ws.cell(row=start_row, column=3, value=f"NIP. {nip}").alignment = self.center_align
        ws.cell(row=start_row, column=3).font = Font(name='Arial', size=11)
        
        return start_row + 1
    
    def export_all_formats(self, all_formats: Dict[int, Dict], bulan: str, tahun: int) -> list:
        """
        Export all formats to Excel files.
        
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
