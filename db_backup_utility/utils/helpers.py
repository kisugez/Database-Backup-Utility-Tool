"""
Helper utilities.

This module provides various helper functions.
"""

import os
import hashlib
from datetime import datetime
from typing import Optional
from db_backup_utility.core.logger import get_logger

logger = get_logger(__name__)


def generate_backup_filename(
    database_name: str,
    backup_type: str = 'full',
    extension: str = 'sql',
    compressed: bool = True,
    timestamp: Optional[datetime] = None
) -> str:
    """
    Generate a standardized backup filename.
    
    Args:
        database_name: Name of the database
        backup_type: Type of backup (full, incremental, differential)
        extension: File extension
        compressed: Whether the backup will be compressed
        timestamp: Optional timestamp (default: current time)
        
    Returns:
        Formatted filename
    """
    if timestamp is None:
        timestamp = datetime.now()
    
    timestamp_str = timestamp.strftime('%Y%m%d_%H%M%S')
    filename = f"{database_name}_{backup_type}_{timestamp_str}.{extension}"
    
    if compressed:
        filename += '.gz'
    
    return filename


def calculate_file_checksum(file_path: str, algorithm: str = 'sha256') -> Optional[str]:
    """
    Calculate checksum of a file.
    
    Args:
        file_path: Path to file
        algorithm: Hash algorithm (sha256, md5, sha1)
        
    Returns:
        Hex digest of file checksum, or None on error
    """
    try:
        hash_obj = hashlib.new(algorithm)
        
        with open(file_path, 'rb') as f:
            # Read in chunks to handle large files
            chunk_size = 1024 * 1024  # 1MB chunks
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                hash_obj.update(chunk)
        
        checksum = hash_obj.hexdigest()
        logger.debug(f"Calculated {algorithm} checksum for {file_path}: {checksum}")
        return checksum
        
    except Exception as e:
        logger.error(f"Failed to calculate checksum: {e}")
        return None


def format_bytes(size: int) -> str:
    """
    Format bytes to human-readable string.
    
    Args:
        size: Size in bytes
        
    Returns:
        Formatted string (e.g., "1.5 GB")
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"


def ensure_directory(directory: str) -> bool:
    """
    Ensure a directory exists, creating it if necessary.
    
    Args:
        directory: Directory path
        
    Returns:
        True if directory exists or was created successfully
    """
    try:
        os.makedirs(directory, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"Failed to create directory {directory}: {e}")
        return False


def validate_file_exists(file_path: str, min_size: int = 0) -> bool:
    """
    Validate that a file exists and meets minimum size requirements.
    
    Args:
        file_path: Path to file
        min_size: Minimum file size in bytes (default: 0)
        
    Returns:
        True if file exists and is valid
    """
    if not os.path.exists(file_path):
        logger.error(f"File does not exist: {file_path}")
        return False
    
    if not os.path.isfile(file_path):
        logger.error(f"Path is not a file: {file_path}")
        return False
    
    file_size = os.path.getsize(file_path)
    if file_size < min_size:
        logger.error(
            f"File is too small: {file_path} "
            f"({file_size} bytes, minimum: {min_size} bytes)"
        )
        return False
    
    return True
