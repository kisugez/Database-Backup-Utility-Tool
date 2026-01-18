"""
Compression utilities.

This module provides compression and decompression functionality.
"""

import gzip
import os
from typing import Optional
from db_backup_utility.core.logger import get_logger

logger = get_logger(__name__)


def compress_file(
    input_path: str,
    output_path: Optional[str] = None,
    compression_level: int = 6,
    remove_original: bool = False
) -> Optional[str]:
    """
    Compress a file using gzip.
    
    Args:
        input_path: Path to file to compress
        output_path: Output path (default: input_path + .gz)
        compression_level: Compression level 1-9 (default: 6)
        remove_original: Whether to remove original file after compression
        
    Returns:
        Path to compressed file, or None on error
    """
    try:
        if not os.path.exists(input_path):
            logger.error(f"Input file not found: {input_path}")
            return None
        
        if output_path is None:
            output_path = input_path + '.gz'
        
        logger.info(f"Compressing file: {input_path}")
        
        # Get file size for logging
        original_size = os.path.getsize(input_path)
        
        # Compress file
        with open(input_path, 'rb') as f_in:
            with gzip.open(output_path, 'wb', compresslevel=compression_level) as f_out:
                # Read in chunks to handle large files
                chunk_size = 1024 * 1024  # 1MB chunks
                while True:
                    chunk = f_in.read(chunk_size)
                    if not chunk:
                        break
                    f_out.write(chunk)
        
        # Get compressed size
        compressed_size = os.path.getsize(output_path)
        compression_ratio = (1 - compressed_size / original_size) * 100
        
        logger.info(
            f"Compression complete: {input_path} -> {output_path} "
            f"({original_size} -> {compressed_size} bytes, "
            f"{compression_ratio:.1f}% reduction)"
        )
        
        # Remove original file if requested
        if remove_original:
            os.remove(input_path)
            logger.info(f"Removed original file: {input_path}")
        
        return output_path
        
    except Exception as e:
        logger.error(f"Compression failed: {e}")
        return None


def decompress_file(
    input_path: str,
    output_path: Optional[str] = None,
    remove_original: bool = False
) -> Optional[str]:
    """
    Decompress a gzip file.
    
    Args:
        input_path: Path to compressed file
        output_path: Output path (default: input_path without .gz)
        remove_original: Whether to remove compressed file after decompression
        
    Returns:
        Path to decompressed file, or None on error
    """
    try:
        if not os.path.exists(input_path):
            logger.error(f"Input file not found: {input_path}")
            return None
        
        if output_path is None:
            # Remove .gz extension
            if input_path.endswith('.gz'):
                output_path = input_path[:-3]
            else:
                output_path = input_path + '.decompressed'
        
        logger.info(f"Decompressing file: {input_path}")
        
        # Decompress file
        with gzip.open(input_path, 'rb') as f_in:
            with open(output_path, 'wb') as f_out:
                # Read in chunks to handle large files
                chunk_size = 1024 * 1024  # 1MB chunks
                while True:
                    chunk = f_in.read(chunk_size)
                    if not chunk:
                        break
                    f_out.write(chunk)
        
        logger.info(f"Decompression complete: {input_path} -> {output_path}")
        
        # Remove original file if requested
        if remove_original:
            os.remove(input_path)
            logger.info(f"Removed compressed file: {input_path}")
        
        return output_path
        
    except Exception as e:
        logger.error(f"Decompression failed: {e}")
        return None


def is_compressed(file_path: str) -> bool:
    """
    Check if a file is gzip compressed.
    
    Args:
        file_path: Path to file
        
    Returns:
        True if file is gzip compressed
    """
    try:
        with open(file_path, 'rb') as f:
            # Read first 2 bytes (gzip magic number)
            magic = f.read(2)
            return magic == b'\x1f\x8b'
    except Exception:
        return False
