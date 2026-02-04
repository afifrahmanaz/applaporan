"""
Dashboard View for SILAPOR application
Displays statistics and quick actions
"""
import customtkinter as ctk
from typing import Callable

from src.utils.constants import COLORS


class Dashboard(ctk.CTkFrame):
    """Dashboard view with statistics cards and quick actions"""
    
    def __init__(self, parent, db_manager, on_navigate: Callable = None):
        super().__init__(parent, fg_color="transparent")
        
        self.db = db_manager
        self.on_navigate = on_navigate
        
        self.setup_ui()
        self.refresh_data()
    
    def setup_ui(self):
        """Setup dashboard UI"""
        # Page title
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        title = ctk.CTkLabel(
            title_frame,
            text="Dashboard",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(side="left")
        
        subtitle = ctk.CTkLabel(
            title_frame,
            text="Selamat datang di SILAPOR - Sistem Laporan Paspor",
            font=ctk.CTkFont(size=14),
            text_color=COLORS['text_secondary']
        )
        subtitle.pack(side="left", padx=(20, 0))
        
        # Stats cards container
        self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_frame.pack(fill="x", padx=20, pady=20)
        
        # Create stat cards
        self.create_stat_cards()
        
        # Quick actions
        self.create_quick_actions()
        
        # Recent data section
        self.create_recent_section()
    
    def create_stat_cards(self):
        """Create statistics cards"""
        # Configure grid
        for i in range(3):
            self.cards_frame.grid_columnconfigure(i, weight=1, uniform="cards")
        
        # Card 1: Bulan Ini
        self.card_bulan = self.create_card(
            self.cards_frame,
            "📊 Bulan Ini",
            "0",
            "Total penerbitan bulan ini",
            COLORS['primary'],
            0
        )
        
        # Card 2: Tahun Ini
        self.card_tahun = self.create_card(
            self.cards_frame,
            "📈 Tahun Ini",
            "0",
            "Total penerbitan tahun ini",
            COLORS['success'],
            1
        )
        
        # Card 3: Total Records
        self.card_records = self.create_card(
            self.cards_frame,
            "📁 Total Data",
            "0",
            "Jumlah periode tersimpan",
            COLORS['warning'],
            2
        )
    
    def create_card(self, parent, title: str, value: str, subtitle: str, 
                   accent_color: str, column: int) -> dict:
        """Create a statistics card"""
        card = ctk.CTkFrame(parent, corner_radius=15, fg_color=COLORS['card'])
        card.grid(row=0, column=column, padx=10, pady=10, sticky="nsew")
        
        # Accent bar
        accent = ctk.CTkFrame(card, height=4, corner_radius=2, fg_color=accent_color)
        accent.pack(fill="x", padx=20, pady=(20, 10))
        
        # Title
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=14),
            text_color=COLORS['text_secondary']
        )
        title_label.pack(anchor="w", padx=20)
        
        # Value
        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(size=36, weight="bold")
        )
        value_label.pack(anchor="w", padx=20, pady=(5, 0))
        
        # Subtitle
        subtitle_label = ctk.CTkLabel(
            card,
            text=subtitle,
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        )
        subtitle_label.pack(anchor="w", padx=20, pady=(0, 20))
        
        return {
            'card': card,
            'value_label': value_label,
            'subtitle_label': subtitle_label
        }
    
    def create_quick_actions(self):
        """Create quick action buttons"""
        actions_frame = ctk.CTkFrame(self, fg_color="transparent")
        actions_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        title = ctk.CTkLabel(
            actions_frame,
            text="Aksi Cepat",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(anchor="w", pady=(0, 10))
        
        buttons_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        buttons_frame.pack(fill="x")
        
        # Entry button
        entry_btn = ctk.CTkButton(
            buttons_frame,
            text="➕ Entry Data Baru",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=50,
            width=200,
            fg_color=COLORS['primary'],
            hover_color=COLORS['secondary'],
            command=lambda: self.navigate('entry')
        )
        entry_btn.pack(side="left", padx=(0, 10))
        
        # Archive button
        archive_btn = ctk.CTkButton(
            buttons_frame,
            text="📁 Lihat Arsip",
            font=ctk.CTkFont(size=14),
            height=50,
            width=200,
            fg_color=COLORS['card'],
            hover_color=COLORS['card_hover'],
            border_width=1,
            border_color=COLORS['border'],
            command=lambda: self.navigate('archive')
        )
        archive_btn.pack(side="left", padx=10)
    
    def create_recent_section(self):
        """Create recent data section"""
        recent_frame = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS['card'])
        recent_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        header = ctk.CTkFrame(recent_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=15)
        
        title = ctk.CTkLabel(
            header,
            text="📋 Data Terbaru",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(side="left")
        
        # Recent data list
        self.recent_list = ctk.CTkFrame(recent_frame, fg_color="transparent")
        self.recent_list.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Placeholder
        self.no_data_label = ctk.CTkLabel(
            self.recent_list,
            text="Belum ada data. Klik 'Entry Data Baru' untuk mulai.",
            font=ctk.CTkFont(size=14),
            text_color=COLORS['text_secondary']
        )
        self.no_data_label.pack(pady=40)
    
    def navigate(self, destination: str):
        """Navigate to another view"""
        if self.on_navigate:
            self.on_navigate(destination)
    
    def refresh_data(self):
        """Refresh statistics data"""
        try:
            stats = self.db.get_statistics()
            
            # Update cards
            self.card_bulan['value_label'].configure(
                text=str(stats.get('current_month_total', 0))
            )
            self.card_tahun['value_label'].configure(
                text=str(stats.get('current_year_total', 0))
            )
            self.card_records['value_label'].configure(
                text=str(stats.get('total_records', 0))
            )
            
            # Update recent list
            self.update_recent_list()
        except Exception as e:
            print(f"Error refreshing data: {e}")
    
    def update_recent_list(self):
        """Update the recent data list"""
        # Clear existing items
        for widget in self.recent_list.winfo_children():
            widget.destroy()
        
        # Get recent data
        all_data = self.db.get_all_master_data()
        recent = all_data[:5]  # Last 5 entries
        
        if not recent:
            self.no_data_label = ctk.CTkLabel(
                self.recent_list,
                text="Belum ada data. Klik 'Entry Data Baru' untuk mulai.",
                font=ctk.CTkFont(size=14),
                text_color=COLORS['text_secondary']
            )
            self.no_data_label.pack(pady=40)
            return
        
        # Create header
        header_frame = ctk.CTkFrame(self.recent_list, fg_color=COLORS['card_hover'], corner_radius=8)
        header_frame.pack(fill="x", pady=(0, 5))
        
        ctk.CTkLabel(header_frame, text="Periode", width=150, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10, pady=8)
        ctk.CTkLabel(header_frame, text="Total Penerbitan", width=150, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10, pady=8)
        ctk.CTkLabel(header_frame, text="Tanggal Input", width=150, font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10, pady=8)
        
        # Create rows
        for data in recent:
            row_frame = ctk.CTkFrame(self.recent_list, fg_color="transparent")
            row_frame.pack(fill="x", pady=2)
            
            periode = f"{data.bulan} {data.tahun}"
            ctk.CTkLabel(row_frame, text=periode, width=150).pack(side="left", padx=10, pady=8)
            
            # Get total for this period
            laporan = self.db.get_complete_report(data.id)
            total = laporan.get_grand_total() if laporan else 0
            ctk.CTkLabel(row_frame, text=str(total), width=150).pack(side="left", padx=10, pady=8)
            
            date_str = str(data.created_date)[:10] if data.created_date else "-"
            ctk.CTkLabel(row_frame, text=date_str, width=150, text_color=COLORS['text_secondary']).pack(side="left", padx=10, pady=8)
