"""
Azure Blob Storage handler.

This module provides Azure Blob Storage operations.
"""

import os
from typing import List, Optional
from azure.storage.blob import BlobServiceClient, BlobClient
from azure.core.exceptions import AzureError
from db_backup_utility.storage.base import StorageHandler
from db_backup_utility.core.config import StorageConfig


class AzureStorageHandler(StorageHandler):
    """Azure Blob Storage handler implementation."""
    
    def __init__(self, config: StorageConfig):
        """
        Initialize Azure storage handler.
        
        Args:
            config: Storage configuration
        """
        super().__init__(config)
        
        # Build connection string
        connection_string = (
            f"DefaultEndpointsProtocol=https;"
            f"AccountName={config.azure_account_name};"
            f"AccountKey={config.azure_account_key};"
            f"EndpointSuffix=core.windows.net"
        )
        
        # Initialize blob service client
        self.blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        self.container_name = config.azure_container
        self.container_client = self.blob_service_client.get_container_client(self.container_name)
        
        # Create container if it doesn't exist
        try:
            self.container_client.create_container()
        except Exception:
            pass  # Container already exists
        
        self.logger.info(f"Azure storage initialized for container: {self.container_name}")
    
    def upload(self, local_path: str, remote_path: str) -> bool:
        """
        Upload file to Azure Blob Storage.
        
        Args:
            local_path: Path to local file
            remote_path: Blob name
            
        Returns:
            True if upload successful
        """
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=self.container_name,
                blob=remote_path
            )
            
            with open(local_path, 'rb') as data:
                blob_client.upload_blob(data, overwrite=True)
            
            self.logger.info(f"File uploaded to Azure: {remote_path}")
            return True
        except AzureError as e:
            self.logger.error(f"Failed to upload to Azure: {e}")
            return False
    
    def download(self, remote_path: str, local_path: str) -> bool:
        """
        Download file from Azure Blob Storage.
        
        Args:
            remote_path: Blob name
            local_path: Destination path
            
        Returns:
            True if download successful
        """
        try:
            # Create local directory if needed
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            
            blob_client = self.blob_service_client.get_blob_client(
                container=self.container_name,
                blob=remote_path
            )
            
            with open(local_path, 'wb') as download_file:
                download_file.write(blob_client.download_blob().readall())
            
            self.logger.info(f"File downloaded from Azure: {local_path}")
            return True
        except AzureError as e:
            self.logger.error(f"Failed to download from Azure: {e}")
            return False
    
    def list_files(self, prefix: Optional[str] = None) -> List[str]:
        """
        List files in Azure container.
        
        Args:
            prefix: Optional prefix to filter blobs
            
        Returns:
            List of blob names
        """
        try:
            kwargs = {}
            if prefix:
                kwargs['name_starts_with'] = prefix
            
            blobs = self.container_client.list_blobs(**kwargs)
            files = [blob.name for blob in blobs]
            
            self.logger.info(f"Found {len(files)} files in Azure")
            return files
        except AzureError as e:
            self.logger.error(f"Failed to list Azure files: {e}")
            return []
    
    def delete(self, remote_path: str) -> bool:
        """
        Delete file from Azure Blob Storage.
        
        Args:
            remote_path: Blob name
            
        Returns:
            True if deletion successful
        """
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=self.container_name,
                blob=remote_path
            )
            blob_client.delete_blob()
            
            self.logger.info(f"File deleted from Azure: {remote_path}")
            return True
        except AzureError as e:
            self.logger.error(f"Failed to delete from Azure: {e}")
            return False
    
    def exists(self, remote_path: str) -> bool:
        """
        Check if file exists in Azure Blob Storage.
        
        Args:
            remote_path: Blob name
            
        Returns:
            True if file exists
        """
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container=self.container_name,
                blob=remote_path
            )
            return blob_client.exists()
        except AzureError:
            return False
