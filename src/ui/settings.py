"""
Settings View for SILAPOR application
Application settings and configuration
"""
import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import shutil
from datetime import datetime
from typing import Callable

from src.utils.constants import COLORS, DATABASE_PATH


class SettingsView(ctk.CTkFrame):
    """Settings view for application configuration"""
    
    def __init__(self, parent, db_manager, on_navigate: Callable = None):
        super().__init__(parent, fg_color="transparent")
        
        self.db = db_manager
        self.on_navigate = on_navigate
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup settings view UI"""
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title = ctk.CTkLabel(
            header,
            text="⚙️ Pengaturan",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(side="left")
        
        # Scrollable content
        scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Backup section
        self.create_backup_section(scroll_frame)
        
        # Database info section
        self.create_database_section(scroll_frame)
        
        # About section
        self.create_about_section(scroll_frame)
    
    def create_backup_section(self, parent):
        """Create backup section"""
        section = ctk.CTkFrame(parent, corner_radius=15, fg_color=COLORS['card'])
        section.pack(fill="x", pady=(0, 20))
        
        title = ctk.CTkLabel(
            section,
            text="💾 Backup & Restore",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(anchor="w", padx=20, pady=(20, 10))
        
        desc = ctk.CTkLabel(
            section,
            text="Backup database untuk keamanan data atau restore dari backup sebelumnya.",
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        )
        desc.pack(anchor="w", padx=20, pady=(0, 15))
        
        btn_frame = ctk.CTkFrame(section, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Backup button
        backup_btn = ctk.CTkButton(
            btn_frame,
            text="📤 Backup Database",
            height=40,
            width=180,
            fg_color=COLORS['primary'],
            hover_color=COLORS['secondary'],
            command=self.backup_database
        )
        backup_btn.pack(side="left", padx=(0, 10))
        
        # Restore button
        restore_btn = ctk.CTkButton(
            btn_frame,
            text="📥 Restore Database",
            height=40,
            width=180,
            fg_color=COLORS['warning'],
            hover_color="#b45309",
            command=self.restore_database
        )
        restore_btn.pack(side="left")
    
    def create_database_section(self, parent):
        """Create database info section"""
        section = ctk.CTkFrame(parent, corner_radius=15, fg_color=COLORS['card'])
        section.pack(fill="x", pady=(0, 20))
        
        title = ctk.CTkLabel(
            section,
            text="🗄️ Informasi Database",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(anchor="w", padx=20, pady=(20, 10))
        
        info_frame = ctk.CTkFrame(section, fg_color="transparent")
        info_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Database path
        path_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        path_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(
            path_frame,
            text="Lokasi Database:",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=150,
            anchor="w"
        ).pack(side="left")
        
        ctk.CTkLabel(
            path_frame,
            text=os.path.abspath(DATABASE_PATH),
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        ).pack(side="left")
        
        # Database size
        size_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        size_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(
            size_frame,
            text="Ukuran Database:",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=150,
            anchor="w"
        ).pack(side="left")
        
        db_size = self.get_db_size()
        ctk.CTkLabel(
            size_frame,
            text=db_size,
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        ).pack(side="left")
        
        # Total records
        records_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        records_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(
            records_frame,
            text="Total Periode:",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=150,
            anchor="w"
        ).pack(side="left")
        
        stats = self.db.get_statistics()
        ctk.CTkLabel(
            records_frame,
            text=str(stats.get('total_records', 0)),
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        ).pack(side="left")
    
    def create_about_section(self, parent):
        """Create about section"""
        section = ctk.CTkFrame(parent, corner_radius=15, fg_color=COLORS['card'])
        section.pack(fill="x", pady=(0, 20))
        
        title = ctk.CTkLabel(
            section,
            text="ℹ️ Tentang Aplikasi",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(anchor="w", padx=20, pady=(20, 10))
        
        info = """
SILAPOR - Sistem Laporan Paspor
Versi: 1.0.0

Aplikasi desktop untuk mengelola laporan penerbitan paspor.
Fitur:
• Entry data penerbitan paspor per bulan
• Generate otomatis 5 format laporan
• Export ke Excel dan PDF
• Arsip dan pencarian data
• Backup dan restore database

Dikembangkan dengan Python + CustomTkinter
        """
        
        info_label = ctk.CTkLabel(
            section,
            text=info.strip(),
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary'],
            justify="left"
        )
        info_label.pack(anchor="w", padx=20, pady=(0, 20))
    
    def get_db_size(self) -> str:
        """Get database file size"""
        if os.path.exists(DATABASE_PATH):
            size_bytes = os.path.getsize(DATABASE_PATH)
            if size_bytes < 1024:
                return f"{size_bytes} bytes"
            elif size_bytes < 1024 * 1024:
                return f"{size_bytes / 1024:.2f} KB"
            else:
                return f"{size_bytes / (1024 * 1024):.2f} MB"
        return "Database tidak ditemukan"
    
    def backup_database(self):
        """Backup database to selected location"""
        # Ask for save location
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_name = f"silapor_backup_{timestamp}.db"
        
        filepath = filedialog.asksaveasfilename(
            title="Simpan Backup Database",
            defaultextension=".db",
            initialfile=default_name,
            filetypes=[("SQLite Database", "*.db"), ("All files", "*.*")]
        )
        
        if filepath:
            try:
                shutil.copy2(DATABASE_PATH, filepath)
                messagebox.showinfo(
                    "Backup Berhasil",
                    f"Database berhasil dibackup ke:\n{filepath}"
                )
            except Exception as e:
                messagebox.showerror("Error", f"Gagal melakukan backup: {str(e)}")
    
    def restore_database(self):
        """Restore database from backup"""
        # Warning confirmation
        result = messagebox.askyesno(
            "Konfirmasi Restore",
            "PERINGATAN!\n\n"
            "Restore database akan mengganti SEMUA data saat ini dengan data dari backup.\n\n"
            "Tindakan ini tidak dapat dibatalkan.\n\n"
            "Apakah Anda yakin ingin melanjutkan?"
        )
        
        if not result:
            return
        
        # Ask for backup file
        filepath = filedialog.askopenfilename(
            title="Pilih File Backup",
            filetypes=[("SQLite Database", "*.db"), ("All files", "*.*")]
        )
        
        if filepath:
            try:
                # Create backup of current database first
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_path = f"database/silapor_before_restore_{timestamp}.db"
                shutil.copy2(DATABASE_PATH, backup_path)
                
                # Restore
                shutil.copy2(filepath, DATABASE_PATH)
                
                messagebox.showinfo(
                    "Restore Berhasil",
                    f"Database berhasil di-restore!\n\n"
                    f"Backup database sebelumnya disimpan di:\n{backup_path}\n\n"
                    f"Silakan restart aplikasi untuk melihat perubahan."
                )
            except Exception as e:
                messagebox.showerror("Error", f"Gagal melakukan restore: {str(e)}")
