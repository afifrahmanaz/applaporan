"""
Data Processor for SILAPOR application
Generates 5 different report formats from input data
"""
from typing import Dict, List, Any
from src.database.models import LaporanData


class DataProcessor:
    """
    Processes passport data and generates 5 different report formats.
    
    Format 1: Gabungan (Hilang Biasa + Kahar digabung)
    Format 2: Terpisah (Hilang Biasa dan Kahar terpisah)
    Format 3: Per Gender Gabungan (total L/P dari semua kategori)
    Format 4: Per Gender Terpisah (detail per kategori dengan L/P)
    Format 5: Summary Total (grand total keseluruhan)
    """
    
    def __init__(self, laporan: LaporanData):
        self.laporan = laporan
        self.bulan = laporan.master.bulan
        self.tahun = laporan.master.tahun
    
    def generate_all_formats(self) -> Dict[int, Dict[str, Any]]:
        """Generate all 5 report formats"""
        return {
            1: self.generate_format_1(),
            2: self.generate_format_2(),
            3: self.generate_format_3(),
            4: self.generate_format_4(),
            5: self.generate_format_5(),
        }
    
    def generate_format_1(self) -> Dict[str, Any]:
        """
        Format 1: Gabungan (Hilang Biasa + Kahar digabung)
        Menggabungkan hilang biasa dan hilang kahar menjadi satu baris "Hilang Total"
        """
        hilang_biasa = self.laporan.get_hilang_biasa()
        hilang_kahar = self.laporan.get_hilang_kahar()
        
        hilang_total_laki = hilang_biasa.jumlah_laki + hilang_kahar.jumlah_laki
        hilang_total_perempuan = hilang_biasa.jumlah_perempuan + hilang_kahar.jumlah_perempuan
        hilang_total = hilang_total_laki + hilang_total_perempuan
        
        return {
            'format_name': 'Gabungan Hilang',
            'format_number': 1,
            'judul': f'LAPORAN PASPOR HILANG',
            'subtitle': f'Periode: {self.bulan} {self.tahun}',
            'columns': ['Kategori', 'Laki-laki', 'Perempuan', 'Total'],
            'data': [
                {
                    'kategori': 'Paspor Hilang',
                    'laki': hilang_total_laki,
                    'perempuan': hilang_total_perempuan,
                    'total': hilang_total
                }
            ],
            'total': {
                'laki': hilang_total_laki,
                'perempuan': hilang_total_perempuan,
                'total': hilang_total
            },
            'penandatangan': self.laporan.penandatangan
        }
    
    def generate_format_2(self) -> Dict[str, Any]:
        """
        Format 2: Terpisah (Hilang Biasa dan Hilang Kahar terpisah)
        Menampilkan hilang biasa dan hilang kahar sebagai baris terpisah
        """
        hilang_biasa = self.laporan.get_hilang_biasa()
        hilang_kahar = self.laporan.get_hilang_kahar()
        
        data = [
            {
                'kategori': 'Hilang Biasa',
                'laki': hilang_biasa.jumlah_laki,
                'perempuan': hilang_biasa.jumlah_perempuan,
                'total': hilang_biasa.total
            },
            {
                'kategori': 'Hilang Kahar',
                'laki': hilang_kahar.jumlah_laki,
                'perempuan': hilang_kahar.jumlah_perempuan,
                'total': hilang_kahar.total
            }
        ]
        
        total_laki = hilang_biasa.jumlah_laki + hilang_kahar.jumlah_laki
        total_perempuan = hilang_biasa.jumlah_perempuan + hilang_kahar.jumlah_perempuan
        
        return {
            'format_name': 'Terpisah Hilang Kahar',
            'format_number': 2,
            'judul': f'LAPORAN PASPOR HILANG (TERPISAH)',
            'subtitle': f'Periode: {self.bulan} {self.tahun}',
            'columns': ['Kategori', 'Laki-laki', 'Perempuan', 'Total'],
            'data': data,
            'total': {
                'laki': total_laki,
                'perempuan': total_perempuan,
                'total': total_laki + total_perempuan
            },
            'penandatangan': self.laporan.penandatangan
        }
    
    def generate_format_3(self) -> Dict[str, Any]:
        """
        Format 3: Per Gender Gabungan
        Total semua kategori digabung, dikelompokkan per gender
        """
        total_laki = self.laporan.get_total_laki()
        total_perempuan = self.laporan.get_total_perempuan()
        grand_total = total_laki + total_perempuan
        
        return {
            'format_name': 'Per Gender Gabungan',
            'format_number': 3,
            'judul': f'LAPORAN TOTAL PENERBITAN PASPOR',
            'subtitle': f'Periode: {self.bulan} {self.tahun}',
            'columns': ['Jenis Kelamin', 'Jumlah'],
            'data': [
                {'jenis_kelamin': 'Laki-laki', 'jumlah': total_laki},
                {'jenis_kelamin': 'Perempuan', 'jumlah': total_perempuan}
            ],
            'total': {
                'total': grand_total
            },
            'penandatangan': self.laporan.penandatangan
        }
    
    def generate_format_4(self) -> Dict[str, Any]:
        """
        Format 4: Per Gender Terpisah (Detail per Kategori)
        Semua kategori ditampilkan dengan detail per gender
        """
        hilang_biasa = self.laporan.get_hilang_biasa()
        hilang_kahar = self.laporan.get_hilang_kahar()
        baru = self.laporan.get_baru()
        perpanjangan = self.laporan.get_perpanjangan()
        rusak = self.laporan.get_rusak()
        
        data = [
            {
                'kategori': 'Hilang Biasa',
                'laki': hilang_biasa.jumlah_laki,
                'perempuan': hilang_biasa.jumlah_perempuan,
                'total': hilang_biasa.total
            },
            {
                'kategori': 'Hilang Kahar',
                'laki': hilang_kahar.jumlah_laki,
                'perempuan': hilang_kahar.jumlah_perempuan,
                'total': hilang_kahar.total
            },
            {
                'kategori': 'Paspor Baru',
                'laki': baru.jumlah_laki,
                'perempuan': baru.jumlah_perempuan,
                'total': baru.total
            },
            {
                'kategori': 'Perpanjangan',
                'laki': perpanjangan.jumlah_laki,
                'perempuan': perpanjangan.jumlah_perempuan,
                'total': perpanjangan.total
            },
            {
                'kategori': 'Rusak',
                'laki': rusak.jumlah_laki,
                'perempuan': rusak.jumlah_perempuan,
                'total': rusak.total
            }
        ]
        
        total_laki = self.laporan.get_total_laki()
        total_perempuan = self.laporan.get_total_perempuan()
        
        return {
            'format_name': 'Per Gender Terpisah',
            'format_number': 4,
            'judul': f'LAPORAN DETAIL PENERBITAN PASPOR',
            'subtitle': f'Periode: {self.bulan} {self.tahun}',
            'columns': ['Kategori', 'Laki-laki', 'Perempuan', 'Total'],
            'data': data,
            'total': {
                'laki': total_laki,
                'perempuan': total_perempuan,
                'total': total_laki + total_perempuan
            },
            'penandatangan': self.laporan.penandatangan
        }
    
    def generate_format_5(self) -> Dict[str, Any]:
        """
        Format 5: Summary Total
        Ringkasan total keseluruhan penerbitan paspor
        """
        hilang_biasa = self.laporan.get_hilang_biasa()
        hilang_kahar = self.laporan.get_hilang_kahar()
        baru = self.laporan.get_baru()
        perpanjangan = self.laporan.get_perpanjangan()
        rusak = self.laporan.get_rusak()
        
        data = [
            {'kategori': 'Hilang Biasa', 'jumlah': hilang_biasa.total},
            {'kategori': 'Hilang Kahar', 'jumlah': hilang_kahar.total},
            {'kategori': 'Paspor Baru', 'jumlah': baru.total},
            {'kategori': 'Perpanjangan', 'jumlah': perpanjangan.total},
            {'kategori': 'Rusak', 'jumlah': rusak.total},
        ]
        
        grand_total = self.laporan.get_grand_total()
        
        return {
            'format_name': 'Summary Total',
            'format_number': 5,
            'judul': f'RINGKASAN TOTAL PENERBITAN PASPOR',
            'subtitle': f'Periode: {self.bulan} {self.tahun}',
            'columns': ['Kategori', 'Jumlah'],
            'data': data,
            'total': {
                'total': grand_total
            },
            'penandatangan': self.laporan.penandatangan
        }
    
    @staticmethod
    def get_format_description(format_num: int) -> str:
        """Get description of a format by number"""
        descriptions = {
            1: "Gabungan - Hilang Biasa dan Kahar digabung",
            2: "Terpisah - Hilang Biasa dan Kahar terpisah",
            3: "Per Gender Gabungan - Total per jenis kelamin",
            4: "Per Gender Terpisah - Detail per kategori dengan L/P",
            5: "Summary Total - Ringkasan total semua kategori"
        }
        return descriptions.get(format_num, "Unknown format")
