"""
SILAPOR - Sistem Laporan Paspor
Main Application Entry Point

Desktop application for managing passport issuance reports.
"""
import customtkinter as ctk
import os
import sys

# Add project root to path for imports
if getattr(sys, 'frozen', False):
    # Running as compiled exe
    application_path = os.path.dirname(sys.executable)
else:
    # Running as script
    application_path = os.path.dirname(os.path.abspath(__file__))

os.chdir(application_path)
sys.path.insert(0, application_path)

from src.database.db_manager import DatabaseManager
from src.ui.dashboard import Dashboard
from src.ui.entry_form import EntryForm
from src.ui.archive import ArchiveView
from src.ui.settings import SettingsView
from src.utils.constants import (
    WINDOW_TITLE, WINDOW_SIZE, MIN_SIZE, 
    THEME_MODE, THEME_COLOR, COLORS, MENU_ITEMS
)
from src.utils.helpers import ensure_directory


class SILAPORApp:
    """Main application class for SILAPOR"""
    
    def __init__(self):
        # Initialize CustomTkinter
        ctk.set_appearance_mode(THEME_MODE)
        ctk.set_default_color_theme(THEME_COLOR)
        
        # Create main window
        self.root = ctk.CTk()
        self.root.title(WINDOW_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.minsize(*MIN_SIZE)
        
        # Center window on screen
        self.center_window()
        
        # Initialize database
        ensure_directory("database")
        ensure_directory("outputs")
        ensure_directory("signatures")
        self.db = DatabaseManager()
        
        # Current view
        self.current_view = None
        self.current_menu = "dashboard"
        
        # Setup UI
        self.setup_ui()
        
        # Show dashboard
        self.show_dashboard()
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        """Setup main UI with sidebar and content area"""
        # Main container
        self.main_container = ctk.CTkFrame(self.root, fg_color=COLORS['background'])
        self.main_container.pack(fill="both", expand=True)
        
        # Sidebar
        self.create_sidebar()
        
        # Content area
        self.content_frame = ctk.CTkFrame(
            self.main_container, 
            fg_color=COLORS['background'],
            corner_radius=0
        )
        self.content_frame.pack(side="right", fill="both", expand=True)
    
    def create_sidebar(self):
        """Create sidebar navigation"""
        self.sidebar = ctk.CTkFrame(
            self.main_container,
            width=250,
            fg_color=COLORS['sidebar'],
            corner_radius=0
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        
        # Logo/Title section
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=20, pady=30)
        
        logo_label = ctk.CTkLabel(
            logo_frame,
            text="📋 SILAPOR",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        logo_label.pack(anchor="w")
        
        subtitle = ctk.CTkLabel(
            logo_frame,
            text="Sistem Laporan Paspor",
            font=ctk.CTkFont(size=12),
            text_color=COLORS['text_secondary']
        )
        subtitle.pack(anchor="w")
        
        # Separator
        separator = ctk.CTkFrame(self.sidebar, height=1, fg_color=COLORS['border'])
        separator.pack(fill="x", padx=20, pady=10)
        
        # Menu items
        self.menu_buttons = {}
        for item in MENU_ITEMS:
            btn = self.create_menu_button(item)
            self.menu_buttons[item['command']] = btn
    
    def create_menu_button(self, item: dict) -> ctk.CTkButton:
        """Create a sidebar menu button"""
        btn = ctk.CTkButton(
            self.sidebar,
            text=f"  {item['icon']}  {item['text']}",
            anchor="w",
            font=ctk.CTkFont(size=14),
            height=45,
            fg_color="transparent",
            hover_color=COLORS['card_hover'],
            text_color=COLORS['text_secondary'],
            corner_radius=10,
            command=lambda cmd=item['command']: self.handle_menu_click(cmd)
        )
        btn.pack(fill="x", padx=15, pady=3)
        return btn
    
    def update_menu_state(self, active_command: str):
        """Update menu button states"""
        for cmd, btn in self.menu_buttons.items():
            if cmd == active_command:
                btn.configure(
                    fg_color=COLORS['sidebar_active'],
                    text_color=COLORS['text_primary']
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=COLORS['text_secondary']
                )
    
    def handle_menu_click(self, command: str):
        """Handle menu button clicks"""
        if command == "show_dashboard":
            self.show_dashboard()
        elif command == "show_entry_form":
            self.show_entry_form()
        elif command == "show_archive":
            self.show_archive()
        elif command == "show_statistics":
            self.show_statistics()
        elif command == "show_settings":
            self.show_settings()
    
    def clear_content(self):
        """Clear current content"""
        if self.current_view:
            self.current_view.destroy()
            self.current_view = None
    
    def navigate(self, destination: str):
        """Navigate to a view based on destination string"""
        if destination == "dashboard":
            self.show_dashboard()
        elif destination == "entry":
            self.show_entry_form()
        elif destination == "archive":
            self.show_archive()
        elif destination == "settings":
            self.show_settings()
    
    def show_dashboard(self):
        """Show dashboard view"""
        self.clear_content()
        self.update_menu_state("show_dashboard")
        
        self.current_view = Dashboard(
            self.content_frame, 
            self.db,
            on_navigate=self.navigate
        )
        self.current_view.pack(fill="both", expand=True)
    
    def show_entry_form(self, edit_id: int = None):
        """Show entry form view"""
        self.clear_content()
        self.update_menu_state("show_entry_form")
        
        self.current_view = EntryForm(
            self.content_frame,
            self.db,
            on_navigate=self.navigate,
            edit_master_id=edit_id
        )
        self.current_view.pack(fill="both", expand=True)
    
    def show_archive(self):
        """Show archive view"""
        self.clear_content()
        self.update_menu_state("show_archive")
        
        self.current_view = ArchiveView(
            self.content_frame,
            self.db,
            on_navigate=self.navigate,
            on_edit=lambda id: self.show_entry_form(edit_id=id)
        )
        self.current_view.pack(fill="both", expand=True)
    
    def show_statistics(self):
        """Show statistics view (uses dashboard for now)"""
        self.clear_content()
        self.update_menu_state("show_statistics")
        
        # For now, show dashboard with stats
        # Can be expanded to full statistics view later
        self.current_view = Dashboard(
            self.content_frame,
            self.db,
            on_navigate=self.navigate
        )
        self.current_view.pack(fill="both", expand=True)
    
    def show_settings(self):
        """Show settings view"""
        self.clear_content()
        self.update_menu_state("show_settings")
        
        self.current_view = SettingsView(
            self.content_frame,
            self.db,
            on_navigate=self.navigate
        )
        self.current_view.pack(fill="both", expand=True)
    
    def run(self):
        """Run the application"""
        self.root.mainloop()


def main():
    """Application entry point"""
    app = SILAPORApp()
    app.run()


if __name__ == "__main__":
    main()
