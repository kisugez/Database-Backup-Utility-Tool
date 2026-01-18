"""
Factory for creating storage handlers.

This module provides a factory function to create the appropriate storage
handler based on configuration.
"""

from db_backup_utility.core.config import StorageConfig
from db_backup_utility.storage.base import StorageHandler
from db_backup_utility.storage.local_storage import LocalStorageHandler
from db_backup_utility.storage.s3_storage import S3StorageHandler
from db_backup_utility.storage.gcp_storage import GCPStorageHandler
from db_backup_utility.storage.azure_storage import AzureStorageHandler
from db_backup_utility.core.logger import get_logger

logger = get_logger(__name__)


def create_storage_handler(config: StorageConfig) -> StorageHandler:
    """
    Create appropriate storage handler based on configuration.
    
    Args:
        config: Storage configuration
        
    Returns:
        StorageHandler instance for the specified storage type
        
    Raises:
        ValueError: If storage type is not supported
    """
    handlers = {
        'local': LocalStorageHandler,
        's3': S3StorageHandler,
        'gcp': GCPStorageHandler,
        'azure': AzureStorageHandler
    }
    
    storage_type = config.storage_type.lower()
    
    if storage_type not in handlers:
        raise ValueError(
            f"Unsupported storage type: {storage_type}. "
            f"Supported types: {', '.join(handlers.keys())}"
        )
    
    logger.info(f"Creating {storage_type} storage handler")
    return handlers[storage_type](config)
