"""
Base storage handler interface.

This module defines the abstract base class for all storage handlers.
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from db_backup_utility.core.logger import get_logger

logger = get_logger(__name__)


class StorageHandler(ABC):
    """
    Abstract base class for storage handlers.
    
    All storage-specific handlers must implement this interface.
    """
    
    def __init__(self, config):
        """
        Initialize storage handler.
        
        Args:
            config: Storage configuration
        """
        self.config = config
        self.logger = get_logger(self.__class__.__name__)
    
    @abstractmethod
    def upload(self, local_path: str, remote_path: str) -> bool:
        """
        Upload a file to storage.
        
        Args:
            local_path: Path to local file
            remote_path: Destination path in storage
            
        Returns:
            True if upload successful
        """
        pass
    
    @abstractmethod
    def download(self, remote_path: str, local_path: str) -> bool:
        """
        Download a file from storage.
        
        Args:
            remote_path: Path to file in storage
            local_path: Destination path on local filesystem
            
        Returns:
            True if download successful
        """
        pass
    
    @abstractmethod
    def list_files(self, prefix: Optional[str] = None) -> List[str]:
        """
        List files in storage.
        
        Args:
            prefix: Optional prefix to filter files
            
        Returns:
            List of file paths
        """
        pass
    
    @abstractmethod
    def delete(self, remote_path: str) -> bool:
        """
        Delete a file from storage.
        
        Args:
            remote_path: Path to file in storage
            
        Returns:
            True if deletion successful
        """
        pass
    
    @abstractmethod
    def exists(self, remote_path: str) -> bool:
        """
        Check if a file exists in storage.
        
        Args:
            remote_path: Path to file in storage
            
        Returns:
            True if file exists
        """
        pass
