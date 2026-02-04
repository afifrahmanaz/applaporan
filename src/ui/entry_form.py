"""
Entry Form View for SILAPOR application
Form for entering passport data
"""
import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import shutil
from typing import Callable, Optional

from src.utils.constants import COLORS, BULAN_LIST, TAHUN_LIST, KATEGORI_PASPOR, SIGNATURES_FOLDER
from src.utils.helpers import ensure_directory
from src.logic.validators import validate_complete_form
from src.logic.data_processor import DataProcessor
from src.export.excel_exporter import ExcelExporter
from src.export.pdf_exporter import PDFExporter


class EntryForm(ctk.CTkFrame):
    """Entry form for passport data input"""
    
    def __init__(self, parent, db_manager, on_navigate: Callable = None, 
                 edit_master_id: Optional[int] = None):
        super().__init__(parent, fg_color="transparent")
        
        self.db = db_manager
        self.on_navigate = on_navigate
        self.edit_master_id = edit_master_id
        self.ttd_path = ""
        
        # Input fields storage
        self.inputs = {}
        
        self.setup_ui()
        
        # If editing, load existing data
        if self.edit_master_id:
            self.load_existing_data()
    
    def setup_ui(self):
        """Setup entry form UI"""
        # Scrollable frame
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Page title
        title_text = "Edit Data" if self.edit_master_id else "Entry Data Baru"
        title = ctk.CTkLabel(
            self.scroll_frame,
            text=title_text,
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # Periode section
        self.create_periode_section()
        
        # Data paspor section
        self.create_data_section()
        
        # Penandatangan section
        self.create_penandatangan_section()
        
        # Action buttons
        self.create_action_buttons()
    
    def create_periode_section(self):
        """Create periode selection section"""
        section = ctk.CTkFrame(self.scroll_frame, corner_radius=15, fg_color=COLORS['card'])
        section.pack(fill="x", pady=(0, 20))
        
        title = ctk.CTkLabel(
            section,
            text="📅 Periode Laporan",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(anchor="w", padx=20, pady=(20, 10))
        
        fields_frame = ctk.CTkFrame(section, fg_color="transparent")
        fields_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Bulan
        bulan_frame = ctk.CTkFrame(fields_frame, fg_color="transparent")
        bulan_frame.pack(side="left", padx=(0, 20))
        
        ctk.CTkLabel(bulan_frame, text="Bulan", font=ctk.CTkFont(size=14)).pack(anchor="w")
        self.inputs['bulan'] = ctk.CTkComboBox(
            bulan_frame,
            values=BULAN_LIST,
            width=200,
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.inputs['bulan'].pack(pady=(5, 0))
        self.inputs['bulan'].set(BULAN_LIST[0])
        
        # Tahun
        tahun_frame = ctk.CTkFrame(fields_frame, fg_color="transparent")
        tahun_frame.pack(side="left")
        
        ctk.CTkLabel(tahun_frame, text="Tahun", font=ctk.CTkFont(size=14)).pack(anchor="w")
        self.inputs['tahun'] = ctk.CTkComboBox(
            tahun_frame,
            values=[str(t) for t in TAHUN_LIST],
            width=150,
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.inputs['tahun'].pack(pady=(5, 0))
        self.inputs['tahun'].set(str(TAHUN_LIST[0]))
    
    def create_data_section(self):
        """Create data paspor input section"""
        section = ctk.CTkFrame(self.scroll_frame, corner_radius=15, fg_color=COLORS['card'])
        section.pack(fill="x", pady=(0, 20))
        
        title = ctk.CTkLabel(
            section,
            text="📊 Data Penerbitan Paspor",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(anchor="w", padx=20, pady=(20, 10))
        
        # Header
        header_frame = ctk.CTkFrame(section, fg_color=COLORS['card_hover'], corner_radius=8)
        header_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        ctk.CTkLabel(header_frame, text="Kategori", width=200, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10, pady=10)
        ctk.CTkLabel(header_frame, text="Laki-laki", width=120, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10, pady=10)
        ctk.CTkLabel(header_frame, text="Perempuan", width=120, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10, pady=10)
        
        # Input rows
        for kategori in KATEGORI_PASPOR:
            self.create_input_row(section, kategori)
        
        # Padding
        ctk.CTkFrame(section, height=10, fg_color="transparent").pack()
    
    def create_input_row(self, parent, kategori: dict):
        """Create a single input row for a category"""
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=5)
        
        # Label
        ctk.CTkLabel(row, text=kategori['name'], width=200, anchor="w").pack(side="left", padx=10)
        
        # Laki-laki input
        laki_key = f"{kategori['key']}_laki"
        self.inputs[laki_key] = ctk.CTkEntry(
            row,
            width=120,
            height=40,
            placeholder_text="0",
            font=ctk.CTkFont(size=14),
            justify="center"
        )
        self.inputs[laki_key].pack(side="left", padx=10)
        
        # Perempuan input
        perempuan_key = f"{kategori['key']}_perempuan"
        self.inputs[perempuan_key] = ctk.CTkEntry(
            row,
            width=120,
            height=40,
            placeholder_text="0",
            font=ctk.CTkFont(size=14),
            justify="center"
        )
        self.inputs[perempuan_key].pack(side="left", padx=10)
    
    def create_penandatangan_section(self):
        """Create penandatangan input section"""
        section = ctk.CTkFrame(self.scroll_frame, corner_radius=15, fg_color=COLORS['card'])
        section.pack(fill="x", pady=(0, 20))
        
        title = ctk.CTkLabel(
            section,
            text="✍️ Penandatangan",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(anchor="w", padx=20, pady=(20, 10))
        
        fields_frame = ctk.CTkFrame(section, fg_color="transparent")
        fields_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Nama
        nama_frame = ctk.CTkFrame(fields_frame, fg_color="transparent")
        nama_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(nama_frame, text="Nama Lengkap", font=ctk.CTkFont(size=14)).pack(anchor="w")
        self.inputs['nama'] = ctk.CTkEntry(
            nama_frame,
            height=40,
            placeholder_text="Masukkan nama lengkap penandatangan",
            font=ctk.CTkFont(size=14)
        )
        self.inputs['nama'].pack(fill="x", pady=(5, 0))
        
        # NIP and Jabatan row
        nip_jabatan_frame = ctk.CTkFrame(fields_frame, fg_color="transparent")
        nip_jabatan_frame.pack(fill="x", pady=10)
        
        # NIP
        nip_frame = ctk.CTkFrame(nip_jabatan_frame, fg_color="transparent")
        nip_frame.pack(side="left", expand=True, fill="x", padx=(0, 10))
        
        ctk.CTkLabel(nip_frame, text="NIP", font=ctk.CTkFont(size=14)).pack(anchor="w")
        self.inputs['nip'] = ctk.CTkEntry(
            nip_frame,
            height=40,
            placeholder_text="Masukkan NIP",
            font=ctk.CTkFont(size=14)
        )
        self.inputs['nip'].pack(fill="x", pady=(5, 0))
        
        # Jabatan
        jabatan_frame = ctk.CTkFrame(nip_jabatan_frame, fg_color="transparent")
        jabatan_frame.pack(side="left", expand=True, fill="x", padx=(10, 0))
        
        ctk.CTkLabel(jabatan_frame, text="Jabatan", font=ctk.CTkFont(size=14)).pack(anchor="w")
        self.inputs['jabatan'] = ctk.CTkEntry(
            jabatan_frame,
            height=40,
            placeholder_text="Masukkan jabatan",
            font=ctk.CTkFont(size=14)
        )
        self.inputs['jabatan'].pack(fill="x", pady=(5, 0))
        
        # Signature upload
        ttd_frame = ctk.CTkFrame(fields_frame, fg_color="transparent")
        ttd_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(ttd_frame, text="Tanda Tangan (opsional)", font=ctk.CTkFont(size=14)).pack(anchor="w")
        
        ttd_btn_frame = ctk.CTkFrame(ttd_frame, fg_color="transparent")
        ttd_btn_frame.pack(fill="x", pady=(5, 0))
        
        self.ttd_btn = ctk.CTkButton(
            ttd_btn_frame,
            text="📤 Upload Tanda Tangan",
            height=40,
            fg_color=COLORS['card_hover'],
            hover_color=COLORS['border'],
            command=self.upload_signature
        )
        self.ttd_btn.pack(side="left")
        
        self.ttd_label = ctk.CTkLabel(
            ttd_btn_frame,
            text="Belum ada file dipilih",
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        )
        self.ttd_label.pack(side="left", padx=15)
    
    def create_action_buttons(self):
        """Create action buttons"""
        btn_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=20)
        
        # Save button
        save_btn = ctk.CTkButton(
            btn_frame,
            text="💾 Simpan & Generate Laporan",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=50,
            width=280,
            fg_color=COLORS['success'],
            hover_color="#15803d",
            command=self.save_data
        )
        save_btn.pack(side="left", padx=(0, 10))
        
        # Cancel button
        cancel_btn = ctk.CTkButton(
            btn_frame,
            text="❌ Batal",
            font=ctk.CTkFont(size=16),
            height=50,
            width=120,
            fg_color=COLORS['card'],
            hover_color=COLORS['card_hover'],
            border_width=1,
            border_color=COLORS['border'],
            command=lambda: self.on_navigate('dashboard') if self.on_navigate else None
        )
        cancel_btn.pack(side="left")
    
    def upload_signature(self):
        """Handle signature file upload"""
        filetypes = [
            ("Image files", "*.png *.jpg *.jpeg"),
            ("PNG files", "*.png"),
            ("JPEG files", "*.jpg *.jpeg")
        ]
        
        filepath = filedialog.askopenfilename(
            title="Pilih File Tanda Tangan",
            filetypes=filetypes
        )
        
        if filepath:
            # Copy to signatures folder
            ensure_directory(SIGNATURES_FOLDER)
            filename = os.path.basename(filepath)
            dest_path = os.path.join(SIGNATURES_FOLDER, filename)
            
            try:
                shutil.copy2(filepath, dest_path)
                self.ttd_path = dest_path
                self.ttd_label.configure(text=filename)
                self.ttd_btn.configure(text="✅ File Dipilih")
            except Exception as e:
                messagebox.showerror("Error", f"Gagal mengupload file: {str(e)}")
    
    def get_form_data(self) -> dict:
        """Get all form data"""
        data = {}
        
        for key, widget in self.inputs.items():
            if isinstance(widget, ctk.CTkComboBox):
                data[key] = widget.get()
            elif isinstance(widget, ctk.CTkEntry):
                data[key] = widget.get()
        
        return data
    
    def load_existing_data(self):
        """Load existing data for editing"""
        if not self.edit_master_id:
            return
        
        laporan = self.db.get_complete_report(self.edit_master_id)
        if not laporan:
            return
        
        # Set periode
        self.inputs['bulan'].set(laporan.master.bulan)
        self.inputs['tahun'].set(str(laporan.master.tahun))
        
        # Set data paspor
        for kategori in KATEGORI_PASPOR:
            key = kategori['key']
            dp = laporan.data_paspor.get(key)
            if dp:
                laki_key = f"{key}_laki"
                perempuan_key = f"{key}_perempuan"
                self.inputs[laki_key].insert(0, str(dp.jumlah_laki))
                self.inputs[perempuan_key].insert(0, str(dp.jumlah_perempuan))
        
        # Set penandatangan
        if laporan.penandatangan:
            self.inputs['nama'].insert(0, laporan.penandatangan.nama)
            self.inputs['nip'].insert(0, laporan.penandatangan.nip)
            self.inputs['jabatan'].insert(0, laporan.penandatangan.jabatan)
            
            if laporan.penandatangan.ttd_path:
                self.ttd_path = laporan.penandatangan.ttd_path
                self.ttd_label.configure(text=os.path.basename(self.ttd_path))
                self.ttd_btn.configure(text="✅ File Dipilih")
    
    def save_data(self):
        """Validate and save form data"""
        form_data = self.get_form_data()
        
        bulan = form_data.get('bulan', '')
        tahun = int(form_data.get('tahun', 0))
        
        # Prepare data dict for validation
        data = {}
        for kategori in KATEGORI_PASPOR:
            key = kategori['key']
            data[f"{key}_laki"] = form_data.get(f"{key}_laki", '0')
            data[f"{key}_perempuan"] = form_data.get(f"{key}_perempuan", '0')
        
        penandatangan = {
            'nama': form_data.get('nama', ''),
            'nip': form_data.get('nip', ''),
            'jabatan': form_data.get('jabatan', ''),
            'ttd_path': self.ttd_path
        }
        
        # Validate
        is_valid, error_msg, parsed_data = validate_complete_form(
            bulan, tahun, data, penandatangan, self.db, self.edit_master_id
        )
        
        if not is_valid:
            messagebox.showerror("Validasi Gagal", error_msg)
            return
        
        try:
            # Save to database
            if self.edit_master_id:
                self.db.update_complete_report(
                    self.edit_master_id, bulan, tahun, 
                    parsed_data, penandatangan
                )
                master_id = self.edit_master_id
            else:
                master_id = self.db.save_complete_report(
                    bulan, tahun, parsed_data, penandatangan
                )
            
            # Generate reports
            self.generate_reports(master_id)
            
            messagebox.showinfo(
                "Berhasil",
                f"Data berhasil disimpan dan laporan telah digenerate!\n\n"
                f"File tersimpan di: outputs/{tahun}/{bulan}/"
            )
            
            # Navigate back to dashboard
            if self.on_navigate:
                self.on_navigate('dashboard')
                
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menyimpan data: {str(e)}")
    
    def generate_reports(self, master_id: int):
        """Generate all report formats"""
        laporan = self.db.get_complete_report(master_id)
        if not laporan:
            return
        
        processor = DataProcessor(laporan)
        all_formats = processor.generate_all_formats()
        
        bulan = laporan.master.bulan
        tahun = laporan.master.tahun
        
        # Export to Excel
        excel_exporter = ExcelExporter()
        excel_exporter.export_all_formats(all_formats, bulan, tahun)
        
        # Export to PDF
        pdf_exporter = PDFExporter()
        pdf_exporter.export_all_formats(all_formats, bulan, tahun)
