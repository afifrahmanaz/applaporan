"""
Helper functions for SILAPOR application
"""
import os
from datetime import datetime


def ensure_directory(path: str) -> None:
    """Create directory if it doesn't exist"""
    if not os.path.exists(path):
        os.makedirs(path)


def get_output_path(tahun: int, bulan: str) -> str:
    """Get output folder path for a specific month/year"""
    from src.utils.constants import OUTPUT_FOLDER
    path = os.path.join(OUTPUT_FOLDER, str(tahun), bulan)
    ensure_directory(path)
    return path


def get_current_date_str() -> str:
    """Get current date as formatted string"""
    return datetime.now().strftime("%d %B %Y")


def get_current_timestamp() -> str:
    """Get current timestamp for filenames"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def format_number(num: int) -> str:
    """Format number with thousand separator"""
    return f"{num:,}".replace(",", ".")


def get_bulan_index(bulan: str) -> int:
    """Get month index (1-12) from month name"""
    from src.utils.constants import BULAN_LIST
    try:
        return BULAN_LIST.index(bulan) + 1
    except ValueError:
        return 0


def bulan_tahun_to_date(bulan: str, tahun: int) -> datetime:
    """Convert bulan and tahun to datetime object"""
    bulan_idx = get_bulan_index(bulan)
    return datetime(tahun, bulan_idx, 1)


def validate_image_file(filepath: str) -> bool:
    """Check if file is a valid image"""
    if not os.path.exists(filepath):
        return False
    valid_extensions = ['.png', '.jpg', '.jpeg']
    ext = os.path.splitext(filepath)[1].lower()
    return ext in valid_extensions


def get_file_size_mb(filepath: str) -> float:
    """Get file size in MB"""
    if not os.path.exists(filepath):
        return 0
    return os.path.getsize(filepath) / (1024 * 1024)
