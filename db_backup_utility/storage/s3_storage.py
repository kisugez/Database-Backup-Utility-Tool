"""
AWS S3 storage handler.

This module provides AWS S3 storage operations.
"""

import os
from typing import List, Optional
import boto3
from botocore.exceptions import ClientError
from db_backup_utility.storage.base import StorageHandler
from db_backup_utility.core.config import StorageConfig


class S3StorageHandler(StorageHandler):
    """AWS S3 storage handler implementation."""
    
    def __init__(self, config: StorageConfig):
        """
        Initialize S3 storage handler.
        
        Args:
            config: Storage configuration
        """
        super().__init__(config)
        
        # Initialize S3 client
        session_config = {}
        if config.aws_access_key and config.aws_secret_key:
            session_config['aws_access_key_id'] = config.aws_access_key
            session_config['aws_secret_access_key'] = config.aws_secret_key
        
        if config.s3_region:
            session_config['region_name'] = config.s3_region
        
        self.s3_client = boto3.client('s3', **session_config)
        self.bucket_name = config.s3_bucket
        
        self.logger.info(f"S3 storage initialized for bucket: {self.bucket_name}")
    
    def upload(self, local_path: str, remote_path: str) -> bool:
        """
        Upload file to S3.
        
        Args:
            local_path: Path to local file
            remote_path: S3 object key
            
        Returns:
            True if upload successful
        """
        try:
            self.s3_client.upload_file(local_path, self.bucket_name, remote_path)
            self.logger.info(f"File uploaded to S3: s3://{self.bucket_name}/{remote_path}")
            return True
        except ClientError as e:
            self.logger.error(f"Failed to upload to S3: {e}")
            return False
    
    def download(self, remote_path: str, local_path: str) -> bool:
        """
        Download file from S3.
        
        Args:
            remote_path: S3 object key
            local_path: Destination path
            
        Returns:
            True if download successful
        """
        try:
            # Create local directory if needed
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            
            self.s3_client.download_file(self.bucket_name, remote_path, local_path)
            self.logger.info(f"File downloaded from S3: {local_path}")
            return True
        except ClientError as e:
            self.logger.error(f"Failed to download from S3: {e}")
            return False
    
    def list_files(self, prefix: Optional[str] = None) -> List[str]:
        """
        List files in S3 bucket.
        
        Args:
            prefix: Optional prefix to filter objects
            
        Returns:
            List of S3 object keys
        """
        try:
            kwargs = {'Bucket': self.bucket_name}
            if prefix:
                kwargs['Prefix'] = prefix
            
            files = []
            paginator = self.s3_client.get_paginator('list_objects_v2')
            
            for page in paginator.paginate(**kwargs):
                if 'Contents' in page:
                    for obj in page['Contents']:
                        files.append(obj['Key'])
            
            self.logger.info(f"Found {len(files)} files in S3")
            return files
        except ClientError as e:
            self.logger.error(f"Failed to list S3 files: {e}")
            return []
    
    def delete(self, remote_path: str) -> bool:
        """
        Delete file from S3.
        
        Args:
            remote_path: S3 object key
            
        Returns:
            True if deletion successful
        """
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=remote_path)
            self.logger.info(f"File deleted from S3: {remote_path}")
            return True
        except ClientError as e:
            self.logger.error(f"Failed to delete from S3: {e}")
            return False
    
    def exists(self, remote_path: str) -> bool:
        """
        Check if file exists in S3.
        
        Args:
            remote_path: S3 object key
            
        Returns:
            True if file exists
        """
        try:
            self.s3_client.head_object(Bucket=self.bucket_name, Key=remote_path)
            return True
        except ClientError:
            return False
