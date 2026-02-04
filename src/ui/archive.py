"""
Archive View for SILAPOR application
Displays and manages saved data
"""
import customtkinter as ctk
from tkinter import messagebox
import os
from typing import Callable, Optional

from src.utils.constants import COLORS, OUTPUT_FOLDER
from src.utils.helpers import get_output_path


class ArchiveView(ctk.CTkFrame):
    """Archive view for browsing and managing saved data"""
    
    def __init__(self, parent, db_manager, on_navigate: Callable = None,
                 on_edit: Callable = None):
        super().__init__(parent, fg_color="transparent")
        
        self.db = db_manager
        self.on_navigate = on_navigate
        self.on_edit = on_edit
        
        self.selected_id = None
        
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        """Setup archive view UI"""
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title = ctk.CTkLabel(
            header,
            text="📁 Arsip Data",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(side="left")
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            header,
            text="🔄 Refresh",
            width=100,
            fg_color=COLORS['card'],
            hover_color=COLORS['card_hover'],
            border_width=1,
            border_color=COLORS['border'],
            command=self.load_data
        )
        refresh_btn.pack(side="right")
        
        # Search frame
        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=10)
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Cari berdasarkan bulan/tahun...",
            width=300,
            height=40
        )
        self.search_entry.pack(side="left")
        self.search_entry.bind("<KeyRelease>", self.on_search)
        
        # Data table
        self.table_frame = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS['card'])
        self.table_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        # Table header
        header_frame = ctk.CTkFrame(self.table_frame, fg_color=COLORS['card_hover'], corner_radius=8)
        header_frame.pack(fill="x", padx=15, pady=(15, 5))
        
        headers = [
            ("No", 50),
            ("Periode", 150),
            ("Total Penerbitan", 150),
            ("Tanggal Input", 150),
            ("Aksi", 200)
        ]
        
        for text, width in headers:
            ctk.CTkLabel(
                header_frame,
                text=text,
                width=width,
                font=ctk.CTkFont(weight="bold")
            ).pack(side="left", padx=10, pady=10)
        
        # Scrollable data frame
        self.data_frame = ctk.CTkScrollableFrame(
            self.table_frame,
            fg_color="transparent"
        )
        self.data_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
    
    def load_data(self, search_term: str = ""):
        """Load data from database"""
        # Clear existing data
        for widget in self.data_frame.winfo_children():
            widget.destroy()
        
        # Get all data
        all_data = self.db.get_all_master_data()
        
        # Filter if search term provided
        if search_term:
            search_term = search_term.lower()
            all_data = [
                d for d in all_data 
                if search_term in d.bulan.lower() or search_term in str(d.tahun)
            ]
        
        if not all_data:
            no_data = ctk.CTkLabel(
                self.data_frame,
                text="Tidak ada data ditemukan",
                font=ctk.CTkFont(size=14),
                text_color=COLORS['text_secondary']
            )
            no_data.pack(pady=40)
            return
        
        # Create rows
        for idx, data in enumerate(all_data, 1):
            self.create_row(idx, data)
    
    def create_row(self, idx: int, data):
        """Create a data row"""
        row = ctk.CTkFrame(self.data_frame, fg_color="transparent")
        row.pack(fill="x", pady=2)
        
        # Hover effect
        row.bind("<Enter>", lambda e: row.configure(fg_color=COLORS['card_hover']))
        row.bind("<Leave>", lambda e: row.configure(fg_color="transparent"))
        
        # No
        ctk.CTkLabel(row, text=str(idx), width=50).pack(side="left", padx=10, pady=8)
        
        # Periode
        periode = f"{data.bulan} {data.tahun}"
        ctk.CTkLabel(row, text=periode, width=150).pack(side="left", padx=10, pady=8)
        
        # Get total
        laporan = self.db.get_complete_report(data.id)
        total = laporan.get_grand_total() if laporan else 0
        ctk.CTkLabel(row, text=str(total), width=150).pack(side="left", padx=10, pady=8)
        
        # Tanggal Input
        date_str = str(data.created_date)[:10] if data.created_date else "-"
        ctk.CTkLabel(
            row, text=date_str, width=150, 
            text_color=COLORS['text_secondary']
        ).pack(side="left", padx=10, pady=8)
        
        # Actions
        actions_frame = ctk.CTkFrame(row, fg_color="transparent", width=200)
        actions_frame.pack(side="left", padx=10, pady=5)
        
        # View/Open folder button
        open_btn = ctk.CTkButton(
            actions_frame,
            text="📂",
            width=35,
            height=30,
            fg_color=COLORS['primary'],
            hover_color=COLORS['secondary'],
            command=lambda d=data: self.open_folder(d)
        )
        open_btn.pack(side="left", padx=2)
        
        # Edit button
        edit_btn = ctk.CTkButton(
            actions_frame,
            text="✏️",
            width=35,
            height=30,
            fg_color=COLORS['warning'],
            hover_color="#b45309",
            command=lambda d=data: self.edit_data(d)
        )
        edit_btn.pack(side="left", padx=2)
        
        # Delete button
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️",
            width=35,
            height=30,
            fg_color=COLORS['danger'],
            hover_color="#dc2626",
            command=lambda d=data: self.delete_data(d)
        )
        delete_btn.pack(side="left", padx=2)
        
        # Regenerate button
        regen_btn = ctk.CTkButton(
            actions_frame,
            text="🔄",
            width=35,
            height=30,
            fg_color=COLORS['success'],
            hover_color="#15803d",
            command=lambda d=data: self.regenerate_reports(d)
        )
        regen_btn.pack(side="left", padx=2)
    
    def on_search(self, event=None):
        """Handle search input"""
        search_term = self.search_entry.get()
        self.load_data(search_term)
    
    def open_folder(self, data):
        """Open output folder for this data"""
        folder_path = get_output_path(data.tahun, data.bulan)
        
        if os.path.exists(folder_path):
            os.startfile(folder_path)
        else:
            messagebox.showwarning(
                "Folder Tidak Ditemukan",
                f"Folder output untuk {data.bulan} {data.tahun} tidak ditemukan.\n"
                f"Klik tombol regenerate (🔄) untuk membuat laporan baru."
            )
    
    def edit_data(self, data):
        """Edit existing data"""
        if self.on_edit:
            self.on_edit(data.id)
    
    def delete_data(self, data):
        """Delete data with confirmation"""
        result = messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Apakah Anda yakin ingin menghapus data {data.bulan} {data.tahun}?\n\n"
            f"Tindakan ini tidak dapat dibatalkan."
        )
        
        if result:
            try:
                self.db.delete_master_data(data.id)
                messagebox.showinfo("Berhasil", "Data berhasil dihapus")
                self.load_data()
            except Exception as e:
                messagebox.showerror("Error", f"Gagal menghapus data: {str(e)}")
    
    def regenerate_reports(self, data):
        """Regenerate reports for this data"""
        try:
            from src.logic.data_processor import DataProcessor
            from src.export.excel_exporter import ExcelExporter
            from src.export.pdf_exporter import PDFExporter
            
            laporan = self.db.get_complete_report(data.id)
            if not laporan:
                messagebox.showerror("Error", "Data tidak ditemukan")
                return
            
            processor = DataProcessor(laporan)
            all_formats = processor.generate_all_formats()
            
            # Export
            excel_exporter = ExcelExporter()
            excel_exporter.export_all_formats(all_formats, data.bulan, data.tahun)
            
            pdf_exporter = PDFExporter()
            pdf_exporter.export_all_formats(all_formats, data.bulan, data.tahun)
            
            messagebox.showinfo(
                "Berhasil",
                f"Laporan berhasil di-regenerate!\n\n"
                f"File tersimpan di: outputs/{data.tahun}/{data.bulan}/"
            )
            
            # Open folder
            folder_path = get_output_path(data.tahun, data.bulan)
            os.startfile(folder_path)
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal regenerate laporan: {str(e)}")
