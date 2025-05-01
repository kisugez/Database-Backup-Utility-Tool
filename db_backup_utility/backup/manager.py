"""
Backup manager module.

This module orchestrates database backup operations.
"""

import os
import tempfile
from datetime import datetime
from typing import Optional, List
from db_backup_utility.core.config import Config, BackupConfig
from db_backup_utility.databases.base import DatabaseConnector
from db_backup_utility.databases.factory import create_connector
from db_backup_utility.storage.base import StorageHandler
from db_backup_utility.storage.factory import create_storage_handler
from db_backup_utility.utils.compression import compress_file
from db_backup_utility.utils.helpers import (
    generate_backup_filename,
    calculate_file_checksum,
    format_bytes,
    ensure_directory
)
from db_backup_utility.core.logger import get_logger

logger = get_logger(__name__)


class BackupManager:
    """
    Manager class for coordinating database backup operations.
    
    This class handles the entire backup workflow including database
    connection, backup creation, compression, and storage.
    """
    
    def __init__(self, config: Config):
        """
        Initialize backup manager.
        
        Args:
            config: Complete configuration object
        """
        self.config = config
        self.db_connector: Optional[DatabaseConnector] = None
        self.storage_handler: Optional[StorageHandler] = None
        self.temp_dir = tempfile.mkdtemp(prefix='db_backup_')
        logger.info(f"Backup manager initialized with temp dir: {self.temp_dir}")
    
    def initialize(self) -> bool:
        """
        Initialize database connector and storage handler.
        
        Returns:
            True if initialization successful
        """
        try:
            # Create database connector
            self.db_connector = create_connector(self.config.database)
            
            # Test database connection
            with self.db_connector:
                if not self.db_connector.test_connection():
                    logger.error("Database connection test failed")
                    return False
            
            # Create storage handler
            self.storage_handler = create_storage_handler(self.config.storage)
            
            logger.info("Backup manager initialization successful")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize backup manager: {e}")
            return False
    
    def backup_full(self, table_name: Optional[str] = None) -> bool:
        """
        Perform a full database backup.
        
        Args:
            table_name: Optional table name for selective backup
            
        Returns:
            True if backup successful
        """
        try:
            logger.info("Starting full backup operation")
            
            # Determine file extension based on database type
            extensions = {
                'mysql': 'sql',
                'postgresql': 'dump',
                'mongodb': 'bson'
            }
            extension = extensions.get(self.config.database.db_type, 'backup')
            
            # Generate backup filename
            backup_name = table_name or self.config.database.database
            filename = generate_backup_filename(
                database_name=backup_name,
                backup_type='full',
                extension=extension,
                compressed=False  # Will compress separately
            )
            
            # Create temporary backup file path
            temp_backup_path = os.path.join(self.temp_dir, filename)
            
            # Perform database backup
            with self.db_connector:
                if table_name:
                    logger.info(f"Backing up table: {table_name}")
                    success = self.db_connector.backup_table(table_name, temp_backup_path)
                else:
                    logger.info(f"Backing up full database: {self.config.database.database}")
                    # For MongoDB, backup_full creates a directory
                    if self.config.database.db_type == 'mongodb':
                        temp_backup_path = os.path.join(self.temp_dir, 'mongodb_backup')
                    success = self.db_connector.backup_full(temp_backup_path)
                
                if not success:
                    logger.error("Database backup failed")
                    return False
            
            # Get backup size
            if os.path.isdir(temp_backup_path):
                # For directory backups (MongoDB)
                backup_size = sum(
                    os.path.getsize(os.path.join(dirpath, f))
                    for dirpath, dirnames, filenames in os.walk(temp_backup_path)
                    for f in filenames
                )
            else:
                backup_size = os.path.getsize(temp_backup_path)
            
            logger.info(f"Backup created: {format_bytes(backup_size)}")
            
            # Compress backup if configured
            final_backup_path = temp_backup_path
            if self.config.backup and self.config.backup.compress:
                logger.info("Compressing backup...")
                
                if os.path.isdir(temp_backup_path):
                    # For MongoDB, create a tar.gz archive
                    import tarfile
                    archive_path = temp_backup_path + '.tar.gz'
                    with tarfile.open(archive_path, 'w:gz') as tar:
                        tar.add(temp_backup_path, arcname=os.path.basename(temp_backup_path))
                    final_backup_path = archive_path
                else:
                    compressed_path = compress_file(
                        temp_backup_path,
                        compression_level=self.config.backup.compression_level if self.config.backup else 6
                    )
                    if compressed_path:
                        final_backup_path = compressed_path
                    else:
                        logger.warning("Compression failed, using uncompressed backup")
            
            # Calculate checksum
            if os.path.isfile(final_backup_path):
                checksum = calculate_file_checksum(final_backup_path)
                logger.info(f"Backup checksum (SHA256): {checksum}")
            
            # Upload to storage
            remote_path = os.path.basename(final_backup_path)
            logger.info(f"Uploading backup to storage: {remote_path}")
            
            if os.path.isdir(final_backup_path):
                # For directory uploads, need special handling
                logger.error("Directory upload not fully implemented for this storage type")
                return False
            
            if not self.storage_handler.upload(final_backup_path, remote_path):
                logger.error("Failed to upload backup to storage")
                return False
            
            logger.info(f"Backup completed successfully: {remote_path}")
            return True
            
        except Exception as e:
            logger.error(f"Backup operation failed: {e}")
            return False
        finally:
            # Cleanup temporary files
            self._cleanup_temp_files()
    
    def backup_incremental(self) -> bool:
        """
        Perform an incremental backup.
        
        Note: Incremental backups require tracking of previous backup state.
        This is a simplified implementation.
        
        Returns:
            True if backup successful
        """
        logger.info("Incremental backup requested")
        logger.warning(
            "Incremental backup is not fully implemented. "
            "Falling back to full backup."
        )
        return self.backup_full()
    
    def backup_differential(self) -> bool:
        """
        Perform a differential backup.
        
        Note: Differential backups require tracking of last full backup.
        This is a simplified implementation.
        
        Returns:
            True if backup successful
        """
        logger.info("Differential backup requested")
        logger.warning(
            "Differential backup is not fully implemented. "
            "Falling back to full backup."
        )
        return self.backup_full()
    
    def get_database_info(self) -> dict:
        """
        Get information about the database.
        
        Returns:
            Dictionary with database information
        """
        try:
            with self.db_connector:
                size = self.db_connector.get_database_size()
                tables = self.db_connector.get_tables()
                
                return {
                    'database': self.config.database.database,
                    'type': self.config.database.db_type,
                    'size': size,
                    'size_formatted': format_bytes(size),
                    'tables': tables,
                    'table_count': len(tables)
                }
        except Exception as e:
            logger.error(f"Failed to get database info: {e}")
            return {}
    
    def _cleanup_temp_files(self):
        """Clean up temporary files and directories."""
        try:
            import shutil
            if os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
                logger.debug(f"Cleaned up temp directory: {self.temp_dir}")
        except Exception as e:
            logger.warning(f"Failed to clean up temp directory: {e}")
    
    def __del__(self):
        """Destructor to ensure cleanup."""
        self._cleanup_temp_files()
