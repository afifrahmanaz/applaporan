"""
Validators for SILAPOR application
Handles input validation and data integrity checks
"""
from typing import Tuple, Optional
from src.database.db_manager import DatabaseManager
from src.utils.helpers import validate_image_file, get_file_size_mb


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


def validate_periode(bulan: str, tahun: int, db: DatabaseManager, 
                    exclude_master_id: int = None) -> Tuple[bool, str]:
    """
    Validate bulan and tahun combination is unique.
    
    Args:
        bulan: Month name
        tahun: Year
        db: Database manager instance
        exclude_master_id: If editing, exclude this ID from uniqueness check
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not bulan:
        return False, "Bulan harus dipilih"
    
    if not tahun or tahun < 2000 or tahun > 2100:
        return False, "Tahun tidak valid (harus antara 2000-2100)"
    
    # Check for existing record
    existing = db.get_master_by_bulan_tahun(bulan, tahun)
    if existing:
        if exclude_master_id and existing.id == exclude_master_id:
            # It's the same record being edited
            return True, ""
        return False, f"Data untuk {bulan} {tahun} sudah ada dalam database"
    
    return True, ""


def validate_jumlah(value: str, field_name: str) -> Tuple[bool, str, int]:
    """
    Validate numeric input is a valid non-negative integer.
    
    Args:
        value: Input value (string)
        field_name: Name of the field for error message
    
    Returns:
        Tuple of (is_valid, error_message, parsed_value)
    """
    # Empty or whitespace treated as 0
    if not value or not value.strip():
        return True, "", 0
    
    try:
        num = int(value.strip())
        if num < 0:
            return False, f"{field_name}: Jumlah tidak boleh negatif", 0
        return True, "", num
    except ValueError:
        return False, f"{field_name}: Harus berupa angka", 0


def validate_penandatangan(nama: str, nip: str, jabatan: str) -> Tuple[bool, str]:
    """
    Validate penandatangan fields.
    
    Args:
        nama: Name
        nip: NIP
        jabatan: Position
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    errors = []
    
    if not nama or not nama.strip():
        errors.append("Nama penandatangan harus diisi")
    elif len(nama.strip()) > 100:
        errors.append("Nama penandatangan maksimal 100 karakter")
    
    if not nip or not nip.strip():
        errors.append("NIP harus diisi")
    elif len(nip.strip()) > 30:
        errors.append("NIP maksimal 30 karakter")
    
    if not jabatan or not jabatan.strip():
        errors.append("Jabatan harus diisi")
    elif len(jabatan.strip()) > 100:
        errors.append("Jabatan maksimal 100 karakter")
    
    if errors:
        return False, "\n".join(errors)
    
    return True, ""


def validate_signature_file(filepath: str) -> Tuple[bool, str]:
    """
    Validate signature file.
    
    Args:
        filepath: Path to signature file
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not filepath:
        # Signature is optional
        return True, ""
    
    if not validate_image_file(filepath):
        return False, "File tanda tangan harus berformat PNG atau JPG"
    
    size_mb = get_file_size_mb(filepath)
    if size_mb > 2:
        return False, f"Ukuran file tanda tangan terlalu besar ({size_mb:.2f} MB). Maksimal 2 MB"
    
    return True, ""


def validate_all_jumlah(data: dict) -> Tuple[bool, str, dict]:
    """
    Validate all numeric fields in the data dict.
    
    Args:
        data: Dict with keys like 'hilang_biasa_laki', 'hilang_biasa_perempuan', etc.
    
    Returns:
        Tuple of (is_valid, error_message, parsed_data)
    """
    errors = []
    parsed = {}
    
    field_names = {
        'hilang_biasa_laki': 'Hilang Biasa (Laki-laki)',
        'hilang_biasa_perempuan': 'Hilang Biasa (Perempuan)',
        'hilang_kahar_laki': 'Hilang Kahar (Laki-laki)',
        'hilang_kahar_perempuan': 'Hilang Kahar (Perempuan)',
        'baru_laki': 'Paspor Baru (Laki-laki)',
        'baru_perempuan': 'Paspor Baru (Perempuan)',
        'perpanjangan_laki': 'Perpanjangan (Laki-laki)',
        'perpanjangan_perempuan': 'Perpanjangan (Perempuan)',
        'rusak_laki': 'Rusak (Laki-laki)',
        'rusak_perempuan': 'Rusak (Perempuan)',
    }
    
    for key, name in field_names.items():
        value = data.get(key, '')
        is_valid, error, num = validate_jumlah(str(value), name)
        if not is_valid:
            errors.append(error)
        parsed[key] = num
    
    if errors:
        return False, "\n".join(errors), {}
    
    return True, "", parsed


def validate_complete_form(bulan: str, tahun: int, data: dict, 
                          penandatangan: dict, db: DatabaseManager,
                          exclude_master_id: int = None) -> Tuple[bool, str, dict]:
    """
    Validate the complete entry form.
    
    Args:
        bulan: Month
        tahun: Year
        data: Dict with all numeric fields
        penandatangan: Dict with nama, nip, jabatan, ttd_path
        db: Database manager
        exclude_master_id: If editing, exclude this ID
    
    Returns:
        Tuple of (is_valid, error_message, parsed_data)
    """
    errors = []
    
    # Validate periode
    valid, msg = validate_periode(bulan, tahun, db, exclude_master_id)
    if not valid:
        errors.append(msg)
    
    # Validate all numbers
    valid, msg, parsed_data = validate_all_jumlah(data)
    if not valid:
        errors.append(msg)
    
    # Validate penandatangan
    valid, msg = validate_penandatangan(
        penandatangan.get('nama', ''),
        penandatangan.get('nip', ''),
        penandatangan.get('jabatan', '')
    )
    if not valid:
        errors.append(msg)
    
    # Validate signature file
    valid, msg = validate_signature_file(penandatangan.get('ttd_path', ''))
    if not valid:
        errors.append(msg)
    
    if errors:
        return False, "\n\n".join(errors), {}
    
    return True, "", parsed_data
