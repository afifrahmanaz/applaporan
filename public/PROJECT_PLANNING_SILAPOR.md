# 📋 PROJECT PLANNING: SILAPOR
## Sistem Laporan Penerbitan Paspor

---

## 🎯 PROJECT OVERVIEW

**Nama Aplikasi:** SILAPOR (Sistem Laporan Paspor)  
**Jenis:** Desktop Application (Standalone)  
**Platform:** Windows (bisa dikembangkan ke Mac/Linux)  
**Bahasa:** Python 3.12+  
**Target User:** 2 user (internal office)

---

## 📌 OBJEKTIF UTAMA

Membuat aplikasi desktop yang memungkinkan user untuk:

1. **Entry data penerbitan paspor 1x per bulan** dengan input sederhana
2. **Generate otomatis 5 format laporan berbeda** dari satu kali input
3. **Menyimpan dan mengelola arsip** laporan per bulan/tahun
4. **Export laporan** dalam format Excel dan PDF
5. **Menambahkan tanda tangan** (manual upload atau digital)
6. **Tidak memerlukan internet** untuk berfungsi (standalone)

---

## 🏗️ ARSITEKTUR APLIKASI

```
┌─────────────────────────────────────────────────────────────┐
│                    SILAPOR APPLICATION                       │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   UI Layer   │  │ Logic Layer  │  │  Data Layer  │      │
│  │              │  │              │  │              │      │
│  │ CustomTkinter│──│   Python     │──│   SQLite3    │      │
│  │              │  │   Classes    │  │   Database   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         │                 │                  │              │
│         └─────────────────┴──────────────────┘              │
│                           │                                  │
│  ┌────────────────────────┴────────────────────────┐        │
│  │          Export & Report Generation             │        │
│  │  ┌──────────────┐         ┌──────────────┐     │        │
│  │  │ Excel Export │         │  PDF Export  │     │        │
│  │  │  (openpyxl)  │         │ (reportlab)  │     │        │
│  │  └──────────────┘         └──────────────┘     │        │
│  └─────────────────────────────────────────────────┘        │
└─────────────────────────────────────────────────────────────┘
```

---

## 🛠️ TECH STACK & DEPENDENCIES

### **Core Technologies:**
```
Python 3.12+
├── UI Framework: customtkinter (modern UI)
├── Database: sqlite3 (built-in)
├── Excel Processing: openpyxl + pandas
├── PDF Generation: reportlab
├── Image Handling: Pillow (PIL)
├── Data Visualization: matplotlib (optional)
└── Packaging: PyInstaller (untuk .exe)
```

### **Install Commands:**
```bash
pip install customtkinter
pip install openpyxl
pip install pandas
pip install reportlab
pip install Pillow
pip install matplotlib
pip install pyinstaller
```

---

## 📊 DATABASE SCHEMA

### **Tabel 1: master_data**
```sql
CREATE TABLE master_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bulan TEXT NOT NULL,           -- 'Januari', 'Februari', dst
    tahun INTEGER NOT NULL,         -- 2026, 2025, dst
    created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    user_input TEXT,                -- Nama user yang input
    UNIQUE(bulan, tahun)            -- Tidak boleh duplikat bulan+tahun
);
```

### **Tabel 2: data_paspor**
```sql
CREATE TABLE data_paspor (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    master_id INTEGER NOT NULL,
    kategori TEXT NOT NULL,        -- 'hilang_biasa', 'hilang_kahar', 'baru', 'perpanjangan', 'rusak'
    jumlah_laki INTEGER DEFAULT 0,
    jumlah_perempuan INTEGER DEFAULT 0,
    FOREIGN KEY (master_id) REFERENCES master_data(id) ON DELETE CASCADE
);
```

### **Tabel 3: penandatangan**
```sql
CREATE TABLE penandatangan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    master_id INTEGER NOT NULL,
    nama TEXT,
    nip TEXT,
    jabatan TEXT,
    ttd_path TEXT,                 -- Path ke file tanda tangan
    FOREIGN KEY (master_id) REFERENCES master_data(id) ON DELETE CASCADE
);
```

### **Tabel 4: settings** (Optional)
```sql
CREATE TABLE settings (
    key TEXT PRIMARY KEY,
    value TEXT,
    description TEXT
);
```

---

## 🔄 DATA FLOW & ALGORITMA

### **Flow 1: Input Data**
```
User Input Form
    ↓
Validasi Data (tidak boleh kosong, tidak boleh duplikat bulan+tahun)
    ↓
Simpan ke Database (master_data, data_paspor, penandatangan)
    ↓
Generate 5 Format Otomatis
    ↓
Simpan File ke Folder Output
    ↓
Notifikasi Sukses
```

### **Flow 2: Generate 5 Format**

**INPUT DATA:**
```python
data = {
    'bulan': 'Januari',
    'tahun': 2026,
    'hilang_biasa_laki': 10,
    'hilang_biasa_perempuan': 8,
    'hilang_kahar_laki': 2,
    'hilang_kahar_perempuan': 1,
    'baru_laki': 150,
    'baru_perempuan': 140,
    'perpanjangan_laki': 50,
    'perpanjangan_perempuan': 45,
    'rusak_laki': 5,
    'rusak_perempuan': 3,
    'penandatangan': {
        'nama': 'Nama Lengkap',
        'nip': '123456789',
        'jabatan': 'Kepala Kantor'
    }
}
```

**ALGORITMA PROCESSING:**

#### **Format 1: Gabungan (Hilang + Kahar)**
```python
def generate_format_1(data):
    # Gabungkan hilang biasa + hilang kahar
    hilang_total_laki = data['hilang_biasa_laki'] + data['hilang_kahar_laki']
    hilang_total_perempuan = data['hilang_biasa_perempuan'] + data['hilang_kahar_perempuan']
    hilang_total = hilang_total_laki + hilang_total_perempuan
    
    format_1 = {
        'judul': f'LAPORAN PASPOR HILANG - {data["bulan"].upper()} {data["tahun"]}',
        'data': {
            'Hilang Total': {
                'Laki-laki': hilang_total_laki,
                'Perempuan': hilang_total_perempuan,
                'Total': hilang_total
            }
        }
    }
    return format_1
```

#### **Format 2: Terpisah (Hilang / Kahar)**
```python
def generate_format_2(data):
    format_2 = {
        'judul': f'LAPORAN PASPOR HILANG TERPISAH - {data["bulan"].upper()} {data["tahun"]}',
        'data': {
            'Hilang Biasa': {
                'Laki-laki': data['hilang_biasa_laki'],
                'Perempuan': data['hilang_biasa_perempuan'],
                'Total': data['hilang_biasa_laki'] + data['hilang_biasa_perempuan']
            },
            'Hilang Kahar': {
                'Laki-laki': data['hilang_kahar_laki'],
                'Perempuan': data['hilang_kahar_perempuan'],
                'Total': data['hilang_kahar_laki'] + data['hilang_kahar_perempuan']
            }
        }
    }
    return format_2
```

#### **Format 3: Per Gender Gabungan**
```python
def generate_format_3(data):
    total_laki = (
        data['hilang_biasa_laki'] + data['hilang_kahar_laki'] + 
        data['baru_laki'] + data['perpanjangan_laki'] + data['rusak_laki']
    )
    total_perempuan = (
        data['hilang_biasa_perempuan'] + data['hilang_kahar_perempuan'] + 
        data['baru_perempuan'] + data['perpanjangan_perempuan'] + data['rusak_perempuan']
    )
    
    format_3 = {
        'judul': f'LAPORAN TOTAL PER GENDER - {data["bulan"].upper()} {data["tahun"]}',
        'data': {
            'Total': {
                'Laki-laki': total_laki,
                'Perempuan': total_perempuan,
                'Grand Total': total_laki + total_perempuan
            }
        }
    }
    return format_3
```

#### **Format 4: Per Gender Terpisah (Detail per Kategori)**
```python
def generate_format_4(data):
    format_4 = {
        'judul': f'LAPORAN DETAIL PER KATEGORI - {data["bulan"].upper()} {data["tahun"]}',
        'data': {
            'Hilang Biasa': {
                'Laki-laki': data['hilang_biasa_laki'],
                'Perempuan': data['hilang_biasa_perempuan']
            },
            'Hilang Kahar': {
                'Laki-laki': data['hilang_kahar_laki'],
                'Perempuan': data['hilang_kahar_perempuan']
            },
            'Paspor Baru': {
                'Laki-laki': data['baru_laki'],
                'Perempuan': data['baru_perempuan']
            },
            'Perpanjangan': {
                'Laki-laki': data['perpanjangan_laki'],
                'Perempuan': data['perpanjangan_perempuan']
            },
            'Rusak': {
                'Laki-laki': data['rusak_laki'],
                'Perempuan': data['rusak_perempuan']
            }
        }
    }
    return format_4
```

#### **Format 5: Summary Total**
```python
def generate_format_5(data):
    grand_total = (
        data['hilang_biasa_laki'] + data['hilang_biasa_perempuan'] +
        data['hilang_kahar_laki'] + data['hilang_kahar_perempuan'] +
        data['baru_laki'] + data['baru_perempuan'] +
        data['perpanjangan_laki'] + data['perpanjangan_perempuan'] +
        data['rusak_laki'] + data['rusak_perempuan']
    )
    
    format_5 = {
        'judul': f'RINGKASAN TOTAL PENERBITAN - {data["bulan"].upper()} {data["tahun"]}',
        'data': {
            'Total Keseluruhan': grand_total
        }
    }
    return format_5
```

---

## 📁 STRUKTUR FOLDER PROJECT

```
SILAPOR/
│
├── main.py                      # Entry point aplikasi
├── requirements.txt             # List dependencies
├── README.md                    # Dokumentasi
│
├── assets/                      # Folder asset
│   ├── logo.png
│   ├── icons/
│   └── fonts/
│
├── database/                    # Folder database
│   └── silapor.db              # SQLite database file
│
├── src/                        # Source code
│   ├── __init__.py
│   │
│   ├── ui/                     # UI Components
│   │   ├── __init__.py
│   │   ├── dashboard.py        # Dashboard view
│   │   ├── entry_form.py       # Form entry data
│   │   ├── archive.py          # Archive view
│   │   └── settings.py         # Settings view
│   │
│   ├── database/               # Database layer
│   │   ├── __init__.py
│   │   ├── db_manager.py       # Database operations
│   │   └── models.py           # Data models
│   │
│   ├── logic/                  # Business logic
│   │   ├── __init__.py
│   │   ├── data_processor.py   # Process data algorithms
│   │   └── validators.py       # Validation logic
│   │
│   ├── export/                 # Export modules
│   │   ├── __init__.py
│   │   ├── excel_exporter.py   # Export to Excel
│   │   └── pdf_exporter.py     # Export to PDF
│   │
│   └── utils/                  # Utilities
│       ├── __init__.py
│       ├── helpers.py          # Helper functions
│       └── constants.py        # Constants & configs
│
├── outputs/                    # Folder output laporan
│   ├── 2026/
│   │   ├── Januari/
│   │   │   ├── Format_1_Gabungan.xlsx
│   │   │   ├── Format_1_Gabungan.pdf
│   │   │   ├── Format_2_Terpisah.xlsx
│   │   │   └── ... (10 files total)
│   │   └── Februari/
│   └── 2025/
│
├── signatures/                 # Folder tanda tangan
│   └── ttd_*.png
│
└── build/                      # Build files (generated)
    └── silapor.exe
```

---

## 🎨 UI COMPONENTS SPECIFICATION

### **1. Main Window**
```python
# Window Configuration
WINDOW_TITLE = "SILAPOR - Sistem Laporan Paspor"
WINDOW_SIZE = "1400x800"
MIN_SIZE = "1200x700"
THEME = "blue"  # CustomTkinter theme
MODE = "dark"   # or "light"
```

### **2. Color Palette**
```python
COLORS = {
    'primary': '#2563eb',      # Blue
    'secondary': '#1e40af',    # Dark Blue
    'success': '#16a34a',      # Green
    'warning': '#d97706',      # Orange
    'danger': '#ef4444',       # Red
    'background': '#f0f2f5',   # Light Gray
    'card': '#ffffff',         # White
    'text_primary': '#1e293b', # Dark Gray
    'text_secondary': '#64748b' # Medium Gray
}
```

### **3. Sidebar Menu**
```python
MENU_ITEMS = [
    {'icon': '🏠', 'text': 'Dashboard', 'command': 'show_dashboard'},
    {'icon': '➕', 'text': 'Entry Data', 'command': 'show_entry_form'},
    {'icon': '📁', 'text': 'Arsip', 'command': 'show_archive'},
    {'icon': '📊', 'text': 'Statistik', 'command': 'show_statistics'},
    {'icon': '⚙️', 'text': 'Pengaturan', 'command': 'show_settings'},
]
```

### **4. Dashboard Cards**
```python
STAT_CARDS = [
    {
        'title': 'Bulan Ini',
        'value': '{current_month_total}',
        'change': '+{percentage}% vs bulan lalu',
        'icon': '📊',
        'color': 'blue'
    },
    {
        'title': 'Tahun Ini',
        'value': '{current_year_total}',
        'change': '+{percentage}% vs tahun lalu',
        'icon': '📈',
        'color': 'green'
    },
    {
        'title': 'Total User',
        'value': '2',
        'change': 'Aktif',
        'icon': '👥',
        'color': 'purple'
    }
]
```

---

## 📝 FORM ENTRY SPECIFICATION

### **Input Fields:**
```python
ENTRY_FIELDS = {
    'periode': {
        'bulan': ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 
                  'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'],
        'tahun': [2026, 2025, 2024, 2023, 2022]
    },
    'kategori_paspor': [
        {'name': 'Hilang Biasa', 'key': 'hilang_biasa'},
        {'name': 'Hilang Kahar', 'key': 'hilang_kahar'},
        {'name': 'Paspor Baru', 'key': 'baru'},
        {'name': 'Perpanjangan', 'key': 'perpanjangan'},
        {'name': 'Rusak', 'key': 'rusak'}
    ],
    'penandatangan': {
        'nama': 'Text Input',
        'nip': 'Text Input',
        'jabatan': 'Text Input',
        'ttd': 'File Upload (PNG/JPG)'
    }
}
```

### **Validation Rules:**
```python
VALIDATION_RULES = {
    'bulan_tahun': 'Unique combination (tidak boleh duplikat)',
    'jumlah_input': 'Integer >= 0',
    'nama_penandatangan': 'Required, max 100 chars',
    'nip': 'Required, alphanumeric',
    'jabatan': 'Required, max 100 chars',
    'ttd_file': 'Optional, max 2MB, PNG/JPG only'
}
```

---

## 📤 EXPORT SPECIFICATION

### **Excel Export (openpyxl)**

**Format Setiap Sheet:**
```python
EXCEL_FORMAT = {
    'header': {
        'font': 'Arial Bold 14',
        'alignment': 'center',
        'fill': '#2563eb',
        'text_color': 'white'
    },
    'data': {
        'font': 'Arial 11',
        'border': 'thin',
        'alignment': 'center'
    },
    'total_row': {
        'font': 'Arial Bold 12',
        'fill': '#f0f2f5'
    }
}

# Struktur file Excel
EXCEL_STRUCTURE = {
    'filename': 'Format_{n}_{nama_format}_{bulan}_{tahun}.xlsx',
    'sheets': [
        {
            'name': 'Data Utama',
            'columns': ['Kategori', 'Laki-laki', 'Perempuan', 'Total'],
            'rows': 'Dynamic berdasarkan format'
        }
    ],
    'footer': {
        'penandatangan_section': True,
        'signature_image': True
    }
}
```

### **PDF Export (reportlab)**

```python
PDF_FORMAT = {
    'page_size': 'A4',
    'margins': {
        'top': 2.5,    # cm
        'bottom': 2.5,
        'left': 2.0,
        'right': 2.0
    },
    'header': {
        'title': 'LAPORAN PENERBITAN PASPOR',
        'subtitle': 'Periode: {bulan} {tahun}',
        'font_size': 16,
        'align': 'center'
    },
    'table': {
        'style': 'Table Grid',
        'header_color': '#2563eb',
        'alternate_row_color': '#f8fafc'
    },
    'signature_section': {
        'position': 'bottom-right',
        'image_size': (150, 75),  # pixels
        'include_line': True
    }
}
```

---

## 🔐 SECURITY & DATA INTEGRITY

### **Data Validation:**
```python
# Validasi input
- Semua input numerik harus >= 0
- Bulan+Tahun harus unique (tidak boleh duplikat entry)
- File tanda tangan max 2MB
- Format file TTD: PNG, JPG, JPEG only

# Validasi database
- Foreign key constraints enabled
- ON DELETE CASCADE untuk data terkait
- UNIQUE constraint pada bulan+tahun
```

### **Backup Strategy:**
```python
BACKUP_CONFIG = {
    'auto_backup': True,
    'backup_interval': 'daily',  # or 'weekly'
    'backup_location': './backups/',
    'max_backup_files': 30,  # Keep last 30 backups
    'backup_format': 'silapor_backup_{date}.db'
}
```

---

## 📊 FEATURES CHECKLIST

### **MVP (Minimum Viable Product) - Priority 1**
- [ ] Setup project structure
- [ ] Database creation & schema
- [ ] UI framework (CustomTkinter) setup
- [ ] Dashboard view (basic)
- [ ] Entry form with validation
- [ ] Save data to database
- [ ] Generate 5 format algorithms
- [ ] Excel export (basic)
- [ ] Archive view (list data)
- [ ] Basic search/filter

### **Priority 2**
- [ ] PDF export with formatting
- [ ] Signature upload & display
- [ ] Edit existing data
- [ ] Delete data with confirmation
- [ ] Statistics dashboard with charts
- [ ] Auto-backup functionality
- [ ] Error handling & logging

### **Priority 3 (Nice to Have)**
- [ ] Google Sheets sync (optional)
- [ ] Print preview
- [ ] Multi-user with login
- [ ] Dark/Light mode toggle
- [ ] Export to Google Drive
- [ ] Email notification
- [ ] Audit log (who changed what)

---

## 🚀 DEVELOPMENT TIMELINE

### **Week 1: Foundation**
- Setup Python environment
- Install all dependencies
- Create project structure
- Database schema implementation
- Basic UI layout

### **Week 2: Core Features**
- Entry form complete
- Database CRUD operations
- Basic validation
- Save data functionality

### **Week 3: Export & Processing**
- Implement 5 format algorithms
- Excel export basic
- PDF export basic
- Test all formats

### **Week 4: Archive & UI Polish**
- Archive view complete
- Search & filter
- UI improvements
- Error handling

### **Week 5: Advanced Features**
- Statistics dashboard
- Charts/graphs
- Signature handling
- Edit/Delete features

### **Week 6: Testing**
- Unit testing
- Integration testing
- User acceptance testing
- Bug fixing

### **Week 7: Deployment**
- Build .exe with PyInstaller
- Create installer
- Documentation
- User training materials

---

## 🧪 TESTING PLAN

### **Unit Tests:**
```python
# Test database operations
- test_create_master_data()
- test_create_data_paspor()
- test_update_data()
- test_delete_data()
- test_unique_constraint()

# Test algorithms
- test_format_1_generation()
- test_format_2_generation()
- test_format_3_generation()
- test_format_4_generation()
- test_format_5_generation()

# Test validation
- test_validate_input_positive_numbers()
- test_validate_unique_month_year()
- test_validate_signature_file()

# Test export
- test_excel_export()
- test_pdf_export()
```

### **Integration Tests:**
```python
# End-to-end flow
- test_complete_entry_to_export_flow()
- test_edit_existing_data_flow()
- test_delete_with_cascade()
- test_search_and_filter()
```

---

## 📦 DEPLOYMENT

### **Building Executable:**
```bash
# Using PyInstaller
pyinstaller --onefile --windowed --icon=assets/logo.ico main.py

# With custom spec file
pyinstaller silapor.spec
```

### **PyInstaller Spec Configuration:**
```python
# silapor.spec
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('assets', 'assets'),
        ('database/silapor.db', 'database')
    ],
    hiddenimports=[
        'customtkinter',
        'openpyxl',
        'reportlab',
        'PIL'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='SILAPOR',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/logo.ico'
)
```

### **Distribution Package:**
```
SILAPOR_v1.0/
├── SILAPOR.exe                 # Main executable
├── README.txt                  # User guide
├── INSTALL.txt                 # Installation guide
├── database/                   # Empty database template
│   └── silapor.db
└── assets/                     # Assets (if needed)
    └── ...
```

---

## 📚 DOCUMENTATION REQUIREMENTS

### **User Manual (README):**
- Installation guide
- First-time setup
- How to input data
- How to generate reports
- How to search/filter
- Troubleshooting common issues

### **Technical Documentation:**
- Code structure explanation
- Database schema
- API/Function documentation
- Adding new features guide

### **Developer Notes:**
```markdown
# Quick Start untuk Developer

## Setup Development Environment
1. Clone repository
2. Install Python 3.12+
3. pip install -r requirements.txt
4. python main.py

## Code Style
- Follow PEP 8
- Type hints encouraged
- Docstrings for all functions
- Comment complex logic

## Git Workflow
- main branch: stable production
- develop branch: active development
- feature/* branches: new features
```

---

## ⚠️ KNOWN LIMITATIONS & FUTURE ENHANCEMENTS

### **Current Limitations:**
- Single-user mode (no concurrent editing)
- Local database only (no cloud sync by default)
- Windows-only installer (Mac/Linux need separate builds)
- Manual backup (user must remember to backup)

### **Future Enhancements:**
- Multi-user with role-based access
- Cloud sync (Google Drive/OneDrive)
- Mobile companion app (view-only)
- Automated email reports
- Advanced analytics & forecasting
- API for integration with other systems

---

## 💰 COST BREAKDOWN

### **Development Costs:**
```
Software/Tools:           Rp 0 (All free & open source)
Hardware:                 Existing laptop
Developer Time:           Self-learning (priceless 😊)
Deployment/Distribution:  Rp 0
Maintenance:              Rp 0

TOTAL: Rp 0
```

---

## 🎯 SUCCESS METRICS

### **KPIs:**
- Time to input data: < 5 minutes
- Time to generate all reports: < 10 seconds
- User satisfaction: High (subjective)
- Bug reports: < 5 per month
- Data accuracy: 100%

---

## 📞 SUPPORT & MAINTENANCE

### **Self-Support Resources:**
- Built-in help menu
- User manual (README)
- Error messages with solutions
- Contact info for developer

### **Maintenance Schedule:**
- Weekly: Check for issues
- Monthly: Backup review
- Quarterly: Feature review
- Yearly: Major updates (if needed)

---

## 🔄 VERSION CONTROL

```
v1.0.0 - Initial Release
├── Core features (entry, export, archive)
├── 5 format generation
└── Basic UI

v1.1.0 - First Update (Planned)
├── Statistics dashboard
├── Advanced filtering
└── UI improvements

v2.0.0 - Major Update (Future)
├── Cloud sync
├── Multi-user support
└── Advanced analytics
```

---

## 📋 FINAL CHECKLIST BEFORE DEPLOYMENT

- [ ] All features tested and working
- [ ] Database migrations tested
- [ ] Backup/restore tested
- [ ] .exe builds successfully
- [ ] Tested on clean Windows install
- [ ] User manual complete
- [ ] Installation guide complete
- [ ] Sample data provided
- [ ] Error handling comprehensive
- [ ] Logging implemented
- [ ] Version number set
- [ ] Release notes written

---

## 🎓 LEARNING RESOURCES

Untuk developer yang baru belajar:

### **Python Basics:**
- Official Python Tutorial: https://docs.python.org/3/tutorial/
- Real Python: https://realpython.com/

### **CustomTkinter:**
- Documentation: https://customtkinter.tomschimansky.com/
- GitHub Examples: https://github.com/TomSchimansky/CustomTkinter

### **Database (SQLite):**
- SQLite Tutorial: https://www.sqlitetutorial.net/
- Python SQLite3: https://docs.python.org/3/library/sqlite3.html

### **Data Processing:**
- Pandas: https://pandas.pydata.org/docs/
- Openpyxl: https://openpyxl.readthedocs.io/

### **PDF Generation:**
- ReportLab: https://www.reportlab.com/docs/reportlab-userguide.pdf

---

## 🚀 NEXT STEPS

### **Immediate Actions:**
1. ✅ Setup Python environment
2. ✅ Create project folder structure
3. ✅ Initialize Git repository
4. ✅ Install all dependencies
5. ✅ Create initial database schema

### **Start Coding:**
```bash
# Step 1: Create main.py
# Step 2: Create database manager
# Step 3: Create basic UI window
# Step 4: Add dashboard view
# Step 5: Add entry form
# ... continue iteratively
```

---

## 📄 SAMPLE CODE TO GET STARTED

### **main.py (Starter Template):**
```python
import customtkinter as ctk
from src.database.db_manager import DatabaseManager
from src.ui.dashboard import Dashboard

class SILAPORApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("SILAPOR - Sistem Laporan Paspor")
        self.root.geometry("1400x800")
        
        # Initialize database
        self.db = DatabaseManager()
        
        # Setup UI
        self.setup_ui()
        
    def setup_ui(self):
        # Create main container
        self.main_container = ctk.CTkFrame(self.root)
        self.main_container.pack(fill="both", expand=True)
        
        # Load dashboard
        self.dashboard = Dashboard(self.main_container, self.db)
        self.dashboard.pack(fill="both", expand=True)
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = SILAPORApp()
    app.run()
```

---

## 📞 CONTACT & COLLABORATION

Untuk pertanyaan atau bantuan development:
- GitHub Issues: [Repository Link]
- Email: [Your Email]
- Documentation: [Link to Wiki/Docs]

---

**Document Version:** 1.0  
**Last Updated:** 2026-02-04  
**Prepared By:** Project Planning Team  
**Status:** Ready for Development

---

## 🎯 SUMMARY

Aplikasi SILAPOR adalah desktop application standalone yang:
- ✅ **Mudah digunakan** - Input sekali, generate 5 format otomatis
- ✅ **Gratis 100%** - Semua tools & libraries open source
- ✅ **Tidak butuh internet** - Berjalan offline
- ✅ **Ringan** - ~100MB setelah di-package
- ✅ **Scalable** - Bisa dikembangkan lebih lanjut
- ✅ **Maintainable** - Code structure yang jelas

**Target Completion:** 7 minggu (sambil belajar)  
**Budget:** Rp 0  
**ROI:** Menghemat waktu pembuatan laporan dari 2 jam → 5 menit

---

**Ready to start? Let's build this! 🚀**
