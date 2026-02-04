"""
Constants and configuration for SILAPOR application
"""

# Window Configuration
WINDOW_TITLE = "SILAPOR - Sistem Laporan Paspor"
WINDOW_SIZE = "1400x800"
MIN_SIZE = (1200, 700)

# Theme
THEME_MODE = "dark"  # "dark" or "light"
THEME_COLOR = "blue"

# Color Palette
COLORS = {
    'primary': '#2563eb',
    'secondary': '#1e40af',
    'success': '#16a34a',
    'warning': '#d97706',
    'danger': '#ef4444',
    'background': '#1a1a2e',
    'card': '#16213e',
    'card_hover': '#1f3460',
    'text_primary': '#ffffff',
    'text_secondary': '#94a3b8',
    'border': '#334155',
    'sidebar': '#0f0f23',
    'sidebar_active': '#2563eb',
}

# Light mode colors
COLORS_LIGHT = {
    'primary': '#2563eb',
    'secondary': '#1e40af',
    'success': '#16a34a',
    'warning': '#d97706',
    'danger': '#ef4444',
    'background': '#f0f2f5',
    'card': '#ffffff',
    'card_hover': '#f8fafc',
    'text_primary': '#1e293b',
    'text_secondary': '#64748b',
    'border': '#e2e8f0',
    'sidebar': '#ffffff',
    'sidebar_active': '#2563eb',
}

# Month names in Indonesian
BULAN_LIST = [
    'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
    'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'
]

# Year list
TAHUN_LIST = [2026, 2025, 2024, 2023, 2022, 2021, 2020]

# Passport categories
KATEGORI_PASPOR = [
    {'name': 'Hilang Biasa', 'key': 'hilang_biasa'},
    {'name': 'Hilang Kahar', 'key': 'hilang_kahar'},
    {'name': 'Paspor Baru', 'key': 'baru'},
    {'name': 'Perpanjangan', 'key': 'perpanjangan'},
    {'name': 'Rusak', 'key': 'rusak'}
]

# Menu items
MENU_ITEMS = [
    {'icon': '🏠', 'text': 'Dashboard', 'command': 'show_dashboard'},
    {'icon': '➕', 'text': 'Entry Data', 'command': 'show_entry_form'},
    {'icon': '📁', 'text': 'Arsip', 'command': 'show_archive'},
    {'icon': '📊', 'text': 'Statistik', 'command': 'show_statistics'},
    {'icon': '⚙️', 'text': 'Pengaturan', 'command': 'show_settings'},
]

# Database path
DATABASE_PATH = "database/silapor.db"

# Output folder
OUTPUT_FOLDER = "outputs"

# Signatures folder
SIGNATURES_FOLDER = "signatures"

# Export formats
EXCEL_FORMAT = {
    'header': {
        'font_name': 'Arial',
        'font_size': 14,
        'font_bold': True,
        'fill_color': '2563eb',
        'text_color': 'FFFFFF',
        'alignment': 'center'
    },
    'data': {
        'font_name': 'Arial',
        'font_size': 11,
        'border': 'thin',
        'alignment': 'center'
    },
    'total_row': {
        'font_name': 'Arial',
        'font_size': 12,
        'font_bold': True,
        'fill_color': 'f0f2f5'
    }
}

PDF_FORMAT = {
    'page_size': 'A4',
    'margins': {
        'top': 72,  # 1 inch in points
        'bottom': 72,
        'left': 57,  # ~0.8 inch
        'right': 57
    },
    'title_size': 16,
    'subtitle_size': 12,
    'body_size': 10,
    'header_color': (37, 99, 235),  # RGB for #2563eb
}

# Format names for reports
FORMAT_NAMES = {
    1: 'Gabungan_Hilang',
    2: 'Terpisah_Hilang_Kahar',
    3: 'Per_Gender_Gabungan',
    4: 'Per_Gender_Terpisah',
    5: 'Summary_Total'
}
