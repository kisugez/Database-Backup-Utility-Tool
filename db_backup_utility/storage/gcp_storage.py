"""
Google Cloud Storage handler.

This module provides GCP Storage operations.
"""

import os
from typing import List, Optional
from google.cloud import storage
from google.api_core.exceptions import GoogleAPIError
from db_backup_utility.storage.base import StorageHandler
from db_backup_utility.core.config import StorageConfig


class GCPStorageHandler(StorageHandler):
    """Google Cloud Storage handler implementation."""
    
    def __init__(self, config: StorageConfig):
        """
        Initialize GCP storage handler.
        
        Args:
            config: Storage configuration
        """
        super().__init__(config)
        
        # Set credentials file if provided
        if config.gcp_credentials_file:
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = config.gcp_credentials_file
        
        # Initialize GCS client
        if config.gcp_project:
            self.client = storage.Client(project=config.gcp_project)
        else:
            self.client = storage.Client()
        
        self.bucket = self.client.bucket(config.gcp_bucket)
        self.bucket_name = config.gcp_bucket
        
        self.logger.info(f"GCP storage initialized for bucket: {self.bucket_name}")
    
    def upload(self, local_path: str, remote_path: str) -> bool:
        """
        Upload file to GCS.
        
        Args:
            local_path: Path to local file
            remote_path: GCS object name
            
        Returns:
            True if upload successful
        """
        try:
            blob = self.bucket.blob(remote_path)
            blob.upload_from_filename(local_path)
            self.logger.info(f"File uploaded to GCS: gs://{self.bucket_name}/{remote_path}")
            return True
        except GoogleAPIError as e:
            self.logger.error(f"Failed to upload to GCS: {e}")
            return False
    
    def download(self, remote_path: str, local_path: str) -> bool:
        """
        Download file from GCS.
        
        Args:
            remote_path: GCS object name
            local_path: Destination path
            
        Returns:
            True if download successful
        """
        try:
            # Create local directory if needed
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            
            blob = self.bucket.blob(remote_path)
            blob.download_to_filename(local_path)
            self.logger.info(f"File downloaded from GCS: {local_path}")
            return True
        except GoogleAPIError as e:
            self.logger.error(f"Failed to download from GCS: {e}")
            return False
    
    def list_files(self, prefix: Optional[str] = None) -> List[str]:
        """
        List files in GCS bucket.
        
        Args:
            prefix: Optional prefix to filter objects
            
        Returns:
            List of GCS object names
        """
        try:
            blobs = self.client.list_blobs(self.bucket_name, prefix=prefix)
            files = [blob.name for blob in blobs]
            
            self.logger.info(f"Found {len(files)} files in GCS")
            return files
        except GoogleAPIError as e:
            self.logger.error(f"Failed to list GCS files: {e}")
            return []
    
    def delete(self, remote_path: str) -> bool:
        """
        Delete file from GCS.
        
        Args:
            remote_path: GCS object name
            
        Returns:
            True if deletion successful
        """
        try:
            blob = self.bucket.blob(remote_path)
            blob.delete()
            self.logger.info(f"File deleted from GCS: {remote_path}")
            return True
        except GoogleAPIError as e:
            self.logger.error(f"Failed to delete from GCS: {e}")
            return False
    
    def exists(self, remote_path: str) -> bool:
        """
        Check if file exists in GCS.
        
        Args:
            remote_path: GCS object name
            
        Returns:
            True if file exists
        """
        try:
            blob = self.bucket.blob(remote_path)
            return blob.exists()
        except GoogleAPIError:
            return False
