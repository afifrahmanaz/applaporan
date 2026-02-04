"""
Database Manager for SILAPOR application
Handles all SQLite database operations
"""
import sqlite3
import os
from datetime import datetime
from typing import List, Optional, Tuple

from src.database.models import MasterData, DataPaspor, Penandatangan, LaporanData
from src.utils.constants import DATABASE_PATH, KATEGORI_PASPOR
from src.utils.helpers import ensure_directory


class DatabaseManager:
    """Manages all database operations for SILAPOR"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or DATABASE_PATH
        # Ensure database directory exists
        ensure_directory(os.path.dirname(self.db_path))
        self.init_database()
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection with foreign keys enabled"""
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create master_data table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS master_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bulan TEXT NOT NULL,
                tahun INTEGER NOT NULL,
                created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                user_input TEXT,
                UNIQUE(bulan, tahun)
            )
        """)
        
        # Create data_paspor table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS data_paspor (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                master_id INTEGER NOT NULL,
                kategori TEXT NOT NULL,
                jumlah_laki INTEGER DEFAULT 0,
                jumlah_perempuan INTEGER DEFAULT 0,
                FOREIGN KEY (master_id) REFERENCES master_data(id) ON DELETE CASCADE
            )
        """)
        
        # Create penandatangan table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS penandatangan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                master_id INTEGER NOT NULL,
                nama TEXT,
                nip TEXT,
                jabatan TEXT,
                ttd_path TEXT,
                FOREIGN KEY (master_id) REFERENCES master_data(id) ON DELETE CASCADE
            )
        """)
        
        # Create settings table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT,
                description TEXT
            )
        """)
        
        conn.commit()
        conn.close()
    
    # ==================== Master Data Operations ====================
    
    def create_master_data(self, bulan: str, tahun: int, user_input: str = "") -> int:
        """Create new master data entry. Returns the new ID."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO master_data (bulan, tahun, user_input)
                VALUES (?, ?, ?)
            """, (bulan, tahun, user_input))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            raise ValueError(f"Data untuk {bulan} {tahun} sudah ada!")
        finally:
            conn.close()
    
    def get_master_data(self, master_id: int) -> Optional[MasterData]:
        """Get master data by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM master_data WHERE id = ?", (master_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return MasterData(
                id=row['id'],
                bulan=row['bulan'],
                tahun=row['tahun'],
                created_date=row['created_date'],
                updated_date=row['updated_date'],
                user_input=row['user_input'] or ""
            )
        return None
    
    def get_master_by_bulan_tahun(self, bulan: str, tahun: int) -> Optional[MasterData]:
        """Get master data by bulan and tahun"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM master_data WHERE bulan = ? AND tahun = ?", 
            (bulan, tahun)
        )
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return MasterData(
                id=row['id'],
                bulan=row['bulan'],
                tahun=row['tahun'],
                created_date=row['created_date'],
                updated_date=row['updated_date'],
                user_input=row['user_input'] or ""
            )
        return None
    
    def get_all_master_data(self) -> List[MasterData]:
        """Get all master data entries ordered by date descending"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM master_data 
            ORDER BY tahun DESC, 
            CASE bulan 
                WHEN 'Januari' THEN 1 WHEN 'Februari' THEN 2 WHEN 'Maret' THEN 3
                WHEN 'April' THEN 4 WHEN 'Mei' THEN 5 WHEN 'Juni' THEN 6
                WHEN 'Juli' THEN 7 WHEN 'Agustus' THEN 8 WHEN 'September' THEN 9
                WHEN 'Oktober' THEN 10 WHEN 'November' THEN 11 WHEN 'Desember' THEN 12
            END DESC
        """)
        rows = cursor.fetchall()
        conn.close()
        
        return [
            MasterData(
                id=row['id'],
                bulan=row['bulan'],
                tahun=row['tahun'],
                created_date=row['created_date'],
                updated_date=row['updated_date'],
                user_input=row['user_input'] or ""
            )
            for row in rows
        ]
    
    def update_master_data(self, master_id: int, bulan: str, tahun: int, user_input: str = ""):
        """Update existing master data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE master_data 
            SET bulan = ?, tahun = ?, user_input = ?, updated_date = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (bulan, tahun, user_input, master_id))
        
        conn.commit()
        conn.close()
    
    def delete_master_data(self, master_id: int):
        """Delete master data and all related records (CASCADE)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM master_data WHERE id = ?", (master_id,))
        
        conn.commit()
        conn.close()
    
    # ==================== Data Paspor Operations ====================
    
    def create_data_paspor(self, master_id: int, kategori: str, 
                           jumlah_laki: int, jumlah_perempuan: int) -> int:
        """Create new data paspor entry"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO data_paspor (master_id, kategori, jumlah_laki, jumlah_perempuan)
            VALUES (?, ?, ?, ?)
        """, (master_id, kategori, jumlah_laki, jumlah_perempuan))
        
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return new_id
    
    def get_data_paspor_by_master(self, master_id: int) -> List[DataPaspor]:
        """Get all data paspor for a master ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM data_paspor WHERE master_id = ?", 
            (master_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        
        return [
            DataPaspor(
                id=row['id'],
                master_id=row['master_id'],
                kategori=row['kategori'],
                jumlah_laki=row['jumlah_laki'],
                jumlah_perempuan=row['jumlah_perempuan']
            )
            for row in rows
        ]
    
    def update_data_paspor(self, data_id: int, jumlah_laki: int, jumlah_perempuan: int):
        """Update data paspor entry"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE data_paspor 
            SET jumlah_laki = ?, jumlah_perempuan = ?
            WHERE id = ?
        """, (jumlah_laki, jumlah_perempuan, data_id))
        
        conn.commit()
        conn.close()
    
    # ==================== Penandatangan Operations ====================
    
    def create_penandatangan(self, master_id: int, nama: str, nip: str, 
                             jabatan: str, ttd_path: str = "") -> int:
        """Create new penandatangan entry"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO penandatangan (master_id, nama, nip, jabatan, ttd_path)
            VALUES (?, ?, ?, ?, ?)
        """, (master_id, nama, nip, jabatan, ttd_path))
        
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return new_id
    
    def get_penandatangan_by_master(self, master_id: int) -> Optional[Penandatangan]:
        """Get penandatangan for a master ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM penandatangan WHERE master_id = ?", 
            (master_id,)
        )
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return Penandatangan(
                id=row['id'],
                master_id=row['master_id'],
                nama=row['nama'] or "",
                nip=row['nip'] or "",
                jabatan=row['jabatan'] or "",
                ttd_path=row['ttd_path'] or ""
            )
        return None
    
    def update_penandatangan(self, penandatangan_id: int, nama: str, nip: str,
                             jabatan: str, ttd_path: str = ""):
        """Update penandatangan entry"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE penandatangan 
            SET nama = ?, nip = ?, jabatan = ?, ttd_path = ?
            WHERE id = ?
        """, (nama, nip, jabatan, ttd_path, penandatangan_id))
        
        conn.commit()
        conn.close()
    
    # ==================== Complete Report Operations ====================
    
    def save_complete_report(self, bulan: str, tahun: int, data: dict, 
                            penandatangan_data: dict, user_input: str = "") -> int:
        """
        Save complete report data including master, data_paspor, and penandatangan.
        
        Args:
            bulan: Month name (e.g., 'Januari')
            tahun: Year (e.g., 2026)
            data: Dict with keys like 'hilang_biasa_laki', 'hilang_biasa_perempuan', etc.
            penandatangan_data: Dict with 'nama', 'nip', 'jabatan', 'ttd_path'
            user_input: Username who input the data
        
        Returns:
            master_id of the created record
        """
        # Create master data
        master_id = self.create_master_data(bulan, tahun, user_input)
        
        # Create data paspor for each category
        for kategori in KATEGORI_PASPOR:
            key = kategori['key']
            laki_key = f"{key}_laki"
            perempuan_key = f"{key}_perempuan"
            
            jumlah_laki = data.get(laki_key, 0)
            jumlah_perempuan = data.get(perempuan_key, 0)
            
            self.create_data_paspor(master_id, key, jumlah_laki, jumlah_perempuan)
        
        # Create penandatangan
        self.create_penandatangan(
            master_id,
            penandatangan_data.get('nama', ''),
            penandatangan_data.get('nip', ''),
            penandatangan_data.get('jabatan', ''),
            penandatangan_data.get('ttd_path', '')
        )
        
        return master_id
    
    def get_complete_report(self, master_id: int) -> Optional[LaporanData]:
        """Get complete report data by master ID"""
        master = self.get_master_data(master_id)
        if not master:
            return None
        
        laporan = LaporanData()
        laporan.master = master
        
        # Get data paspor
        data_paspor_list = self.get_data_paspor_by_master(master_id)
        for dp in data_paspor_list:
            laporan.data_paspor[dp.kategori] = dp
        
        # Get penandatangan
        penandatangan = self.get_penandatangan_by_master(master_id)
        if penandatangan:
            laporan.penandatangan = penandatangan
        
        return laporan
    
    def update_complete_report(self, master_id: int, bulan: str, tahun: int,
                              data: dict, penandatangan_data: dict, user_input: str = ""):
        """Update existing complete report"""
        # Update master
        self.update_master_data(master_id, bulan, tahun, user_input)
        
        # Get existing data_paspor records
        existing_data = {dp.kategori: dp for dp in self.get_data_paspor_by_master(master_id)}
        
        # Update or create data_paspor
        for kategori in KATEGORI_PASPOR:
            key = kategori['key']
            laki_key = f"{key}_laki"
            perempuan_key = f"{key}_perempuan"
            
            jumlah_laki = data.get(laki_key, 0)
            jumlah_perempuan = data.get(perempuan_key, 0)
            
            if key in existing_data:
                self.update_data_paspor(existing_data[key].id, jumlah_laki, jumlah_perempuan)
            else:
                self.create_data_paspor(master_id, key, jumlah_laki, jumlah_perempuan)
        
        # Update penandatangan
        existing_penandatangan = self.get_penandatangan_by_master(master_id)
        if existing_penandatangan:
            self.update_penandatangan(
                existing_penandatangan.id,
                penandatangan_data.get('nama', ''),
                penandatangan_data.get('nip', ''),
                penandatangan_data.get('jabatan', ''),
                penandatangan_data.get('ttd_path', '')
            )
        else:
            self.create_penandatangan(
                master_id,
                penandatangan_data.get('nama', ''),
                penandatangan_data.get('nip', ''),
                penandatangan_data.get('jabatan', ''),
                penandatangan_data.get('ttd_path', '')
            )
    
    # ==================== Statistics ====================
    
    def get_statistics(self) -> dict:
        """Get various statistics for dashboard"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        stats = {}
        
        # Total records
        cursor.execute("SELECT COUNT(*) as count FROM master_data")
        stats['total_records'] = cursor.fetchone()['count']
        
        # Current year total (sum all categories)
        current_year = datetime.now().year
        cursor.execute("""
            SELECT COALESCE(SUM(dp.jumlah_laki + dp.jumlah_perempuan), 0) as total
            FROM data_paspor dp
            JOIN master_data md ON dp.master_id = md.id
            WHERE md.tahun = ?
        """, (current_year,))
        stats['current_year_total'] = cursor.fetchone()['total']
        
        # Previous year total
        cursor.execute("""
            SELECT COALESCE(SUM(dp.jumlah_laki + dp.jumlah_perempuan), 0) as total
            FROM data_paspor dp
            JOIN master_data md ON dp.master_id = md.id
            WHERE md.tahun = ?
        """, (current_year - 1,))
        stats['previous_year_total'] = cursor.fetchone()['total']
        
        # Current month total
        from src.utils.constants import BULAN_LIST
        current_month = BULAN_LIST[datetime.now().month - 1]
        cursor.execute("""
            SELECT COALESCE(SUM(dp.jumlah_laki + dp.jumlah_perempuan), 0) as total
            FROM data_paspor dp
            JOIN master_data md ON dp.master_id = md.id
            WHERE md.tahun = ? AND md.bulan = ?
        """, (current_year, current_month))
        stats['current_month_total'] = cursor.fetchone()['total']
        
        conn.close()
        return stats
    
    # ==================== Settings ====================
    
    def get_setting(self, key: str, default: str = "") -> str:
        """Get a setting value"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cursor.fetchone()
        conn.close()
        
        return row['value'] if row else default
    
    def set_setting(self, key: str, value: str, description: str = ""):
        """Set a setting value"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO settings (key, value, description)
            VALUES (?, ?, ?)
        """, (key, value, description))
        
        conn.commit()
        conn.close()
