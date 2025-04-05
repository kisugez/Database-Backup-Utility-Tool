"""
Local filesystem storage handler.

This module provides local filesystem storage operations.
"""

import os
import shutil
from typing import List, Optional
from db_backup_utility.storage.base import StorageHandler
from db_backup_utility.core.config import StorageConfig


class LocalStorageHandler(StorageHandler):
    """Local filesystem storage handler implementation."""
    
    def __init__(self, config: StorageConfig):
        """
        Initialize local storage handler.
        
        Args:
            config: Storage configuration
        """
        super().__init__(config)
        self.base_path = config.local_path
        
        # Create base directory if it doesn't exist
        if self.base_path:
            os.makedirs(self.base_path, exist_ok=True)
            self.logger.info(f"Local storage initialized at {self.base_path}")
    
    def upload(self, local_path: str, remote_path: str) -> bool:
        """
        Copy file to local storage location.
        
        Args:
            local_path: Path to source file
            remote_path: Destination path relative to base path
            
        Returns:
            True if copy successful
        """
        try:
            # Build full destination path
            dest_path = os.path.join(self.base_path, remote_path)
            
            # Create destination directory if needed
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
            
            # Copy file
            shutil.copy2(local_path, dest_path)
            
            self.logger.info(f"File uploaded to local storage: {dest_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to upload file: {e}")
            return False
    
    def download(self, remote_path: str, local_path: str) -> bool:
        """
        Copy file from local storage location.
        
        Args:
            remote_path: Path relative to base path
            local_path: Destination path
            
        Returns:
            True if copy successful
        """
        try:
            # Build full source path
            source_path = os.path.join(self.base_path, remote_path)
            
            # Check if file exists
            if not os.path.exists(source_path):
                self.logger.error(f"File not found: {source_path}")
                return False
            
            # Create destination directory if needed
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            
            # Copy file
            shutil.copy2(source_path, local_path)
            
            self.logger.info(f"File downloaded from local storage: {local_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to download file: {e}")
            return False
    
    def list_files(self, prefix: Optional[str] = None) -> List[str]:
        """
        List files in local storage.
        
        Args:
            prefix: Optional prefix to filter files
            
        Returns:
            List of file paths relative to base path
        """
        try:
            files = []
            search_path = os.path.join(self.base_path, prefix) if prefix else self.base_path
            
            for root, dirs, filenames in os.walk(search_path):
                for filename in filenames:
                    full_path = os.path.join(root, filename)
                    # Get path relative to base_path
                    rel_path = os.path.relpath(full_path, self.base_path)
                    files.append(rel_path)
            
            self.logger.info(f"Found {len(files)} files in local storage")
            return files
            
        except Exception as e:
            self.logger.error(f"Failed to list files: {e}")
            return []
    
    def delete(self, remote_path: str) -> bool:
        """
        Delete file from local storage.
        
        Args:
            remote_path: Path relative to base path
            
        Returns:
            True if deletion successful
        """
        try:
            # Build full path
            full_path = os.path.join(self.base_path, remote_path)
            
            # Check if file exists
            if not os.path.exists(full_path):
                self.logger.warning(f"File not found: {full_path}")
                return False
            
            # Delete file
            os.remove(full_path)
            
            self.logger.info(f"File deleted from local storage: {full_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to delete file: {e}")
            return False
    
    def exists(self, remote_path: str) -> bool:
        """
        Check if file exists in local storage.
        
        Args:
            remote_path: Path relative to base path
            
        Returns:
            True if file exists
        """
        full_path = os.path.join(self.base_path, remote_path)
        return os.path.exists(full_path)
