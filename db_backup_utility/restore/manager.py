"""
Restore manager module.

This module orchestrates database restore operations.
"""

import os
import tempfile
from typing import Optional
from db_backup_utility.core.config import Config
from db_backup_utility.databases.base import DatabaseConnector
from db_backup_utility.databases.factory import create_connector
from db_backup_utility.storage.base import StorageHandler
from db_backup_utility.storage.factory import create_storage_handler
from db_backup_utility.utils.compression import decompress_file, is_compressed
from db_backup_utility.utils.helpers import validate_file_exists, format_bytes
from db_backup_utility.core.logger import get_logger

logger = get_logger(__name__)


class RestoreManager:
    """
    Manager class for coordinating database restore operations.
    
    This class handles the entire restore workflow including downloading
    backups, decompression, and database restoration.
    """
    
    def __init__(self, config: Config):
        """
        Initialize restore manager.
        
        Args:
            config: Complete configuration object
        """
        self.config = config
        self.db_connector: Optional[DatabaseConnector] = None
        self.storage_handler: Optional[StorageHandler] = None
        self.temp_dir = tempfile.mkdtemp(prefix='db_restore_')
        logger.info(f"Restore manager initialized with temp dir: {self.temp_dir}")
    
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
            
            logger.info("Restore manager initialization successful")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize restore manager: {e}")
            return False
    
    def restore_full(self, backup_file: str, local_file: bool = False) -> bool:
        """
        Restore a full database backup.
        
        Args:
            backup_file: Path or name of backup file
            local_file: If True, backup_file is a local path; if False, it's in storage
            
        Returns:
            True if restore successful
        """
        try:
            logger.info(f"Starting full restore operation from: {backup_file}")
            
            # Determine local backup path
            if local_file:
                local_backup_path = backup_file
                if not validate_file_exists(local_backup_path):
                    logger.error(f"Backup file not found: {backup_file}")
                    return False
            else:
                # Download from storage
                logger.info(f"Downloading backup from storage: {backup_file}")
                local_backup_path = os.path.join(self.temp_dir, os.path.basename(backup_file))
                
                if not self.storage_handler.download(backup_file, local_backup_path):
                    logger.error("Failed to download backup from storage")
                    return False
                
                logger.info(f"Backup downloaded: {format_bytes(os.path.getsize(local_backup_path))}")
            
            # Decompress if needed
            restore_path = local_backup_path
            if is_compressed(local_backup_path) or local_backup_path.endswith('.gz'):
                logger.info("Decompressing backup...")
                
                # Handle tar.gz archives (MongoDB)
                if local_backup_path.endswith('.tar.gz'):
                    import tarfile
                    extract_dir = os.path.join(self.temp_dir, 'extracted')
                    os.makedirs(extract_dir, exist_ok=True)
                    
                    with tarfile.open(local_backup_path, 'r:gz') as tar:
                        tar.extractall(path=extract_dir)
                    
                    # Find the extracted directory
                    extracted_items = os.listdir(extract_dir)
                    if extracted_items:
                        restore_path = os.path.join(extract_dir, extracted_items[0])
                    else:
                        logger.error("No files found in archive")
                        return False
                else:
                    decompressed_path = decompress_file(local_backup_path)
                    if decompressed_path:
                        restore_path = decompressed_path
                    else:
                        logger.warning("Decompression failed, trying to restore compressed file")
            
            # Perform database restore
            logger.info(f"Restoring database: {self.config.database.database}")
            
            with self.db_connector:
                success = self.db_connector.restore_full(restore_path)
                
                if not success:
                    logger.error("Database restore failed")
                    return False
            
            logger.info("Restore completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Restore operation failed: {e}")
            return False
        finally:
            # Cleanup temporary files
            self._cleanup_temp_files()
    
    def restore_table(
        self,
        backup_file: str,
        table_name: str,
        local_file: bool = False
    ) -> bool:
        """
        Restore a specific table/collection from backup.
        
        Args:
            backup_file: Path or name of backup file
            table_name: Name of table/collection to restore
            local_file: If True, backup_file is a local path; if False, it's in storage
            
        Returns:
            True if restore successful
        """
        try:
            logger.info(f"Starting table restore: {table_name} from {backup_file}")
            
            # Determine local backup path
            if local_file:
                local_backup_path = backup_file
                if not validate_file_exists(local_backup_path):
                    logger.error(f"Backup file not found: {backup_file}")
                    return False
            else:
                # Download from storage
                logger.info(f"Downloading backup from storage: {backup_file}")
                local_backup_path = os.path.join(self.temp_dir, os.path.basename(backup_file))
                
                if not self.storage_handler.download(backup_file, local_backup_path):
                    logger.error("Failed to download backup from storage")
                    return False
            
            # Decompress if needed
            restore_path = local_backup_path
            if is_compressed(local_backup_path) or local_backup_path.endswith('.gz'):
                logger.info("Decompressing backup...")
                
                if local_backup_path.endswith('.tar.gz'):
                    import tarfile
                    extract_dir = os.path.join(self.temp_dir, 'extracted')
                    os.makedirs(extract_dir, exist_ok=True)
                    
                    with tarfile.open(local_backup_path, 'r:gz') as tar:
                        tar.extractall(path=extract_dir)
                    
                    extracted_items = os.listdir(extract_dir)
                    if extracted_items:
                        restore_path = os.path.join(extract_dir, extracted_items[0])
                else:
                    decompressed_path = decompress_file(local_backup_path)
                    if decompressed_path:
                        restore_path = decompressed_path
            
            # Perform table restore
            logger.info(f"Restoring table: {table_name}")
            
            with self.db_connector:
                success = self.db_connector.restore_table(table_name, restore_path)
                
                if not success:
                    logger.error("Table restore failed")
                    return False
            
            logger.info(f"Table restore completed successfully: {table_name}")
            return True
            
        except Exception as e:
            logger.error(f"Table restore operation failed: {e}")
            return False
        finally:
            # Cleanup temporary files
            self._cleanup_temp_files()
    
    def list_available_backups(self, prefix: Optional[str] = None):
        """
        List available backups in storage.
        
        Args:
            prefix: Optional prefix to filter backups
            
        Returns:
            List of backup files
        """
        try:
            backups = self.storage_handler.list_files(prefix)
            logger.info(f"Found {len(backups)} backup(s) in storage")
            return backups
        except Exception as e:
            logger.error(f"Failed to list backups: {e}")
            return []
    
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
