"""
Data models for SILAPOR application
"""
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime


@dataclass
class MasterData:
    """Master data for a reporting period"""
    id: Optional[int] = None
    bulan: str = ""
    tahun: int = 0
    created_date: Optional[datetime] = None
    updated_date: Optional[datetime] = None
    user_input: str = ""


@dataclass
class DataPaspor:
    """Passport data per category"""
    id: Optional[int] = None
    master_id: int = 0
    kategori: str = ""
    jumlah_laki: int = 0
    jumlah_perempuan: int = 0
    
    @property
    def total(self) -> int:
        return self.jumlah_laki + self.jumlah_perempuan


@dataclass
class Penandatangan:
    """Signatory data"""
    id: Optional[int] = None
    master_id: int = 0
    nama: str = ""
    nip: str = ""
    jabatan: str = ""
    ttd_path: str = ""


@dataclass
class LaporanData:
    """Complete report data structure"""
    master: MasterData = field(default_factory=MasterData)
    data_paspor: dict = field(default_factory=dict)
    penandatangan: Penandatangan = field(default_factory=Penandatangan)
    
    def get_hilang_biasa(self) -> DataPaspor:
        return self.data_paspor.get('hilang_biasa', DataPaspor())
    
    def get_hilang_kahar(self) -> DataPaspor:
        return self.data_paspor.get('hilang_kahar', DataPaspor())
    
    def get_baru(self) -> DataPaspor:
        return self.data_paspor.get('baru', DataPaspor())
    
    def get_perpanjangan(self) -> DataPaspor:
        return self.data_paspor.get('perpanjangan', DataPaspor())
    
    def get_rusak(self) -> DataPaspor:
        return self.data_paspor.get('rusak', DataPaspor())
    
    def get_total_laki(self) -> int:
        total = 0
        for dp in self.data_paspor.values():
            total += dp.jumlah_laki
        return total
    
    def get_total_perempuan(self) -> int:
        total = 0
        for dp in self.data_paspor.values():
            total += dp.jumlah_perempuan
        return total
    
    def get_grand_total(self) -> int:
        return self.get_total_laki() + self.get_total_perempuan()
