"""
Configuration module for database backup utility.

This module handles loading and validating configuration from various sources.
"""

import os
import json
import yaml
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from db_backup_utility.core.logger import get_logger

logger = get_logger(__name__)


@dataclass
class DatabaseConfig:
    """Configuration for database connection."""
    
    db_type: str  # mysql, postgresql, mongodb
    host: str
    port: int
    username: str
    password: str
    database: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return asdict(self)
    
    def __repr__(self):
        """String representation with password hidden."""
        return (
            f"DatabaseConfig(db_type={self.db_type}, host={self.host}, "
            f"port={self.port}, username={self.username}, "
            f"password=*****, database={self.database})"
        )


@dataclass
class StorageConfig:
    """Configuration for storage backends."""
    
    storage_type: str  # local, s3, gcp, azure
    local_path: Optional[str] = None
    
    # AWS S3
    s3_bucket: Optional[str] = None
    s3_region: Optional[str] = None
    aws_access_key: Optional[str] = None
    aws_secret_key: Optional[str] = None
    
    # GCP Storage
    gcp_bucket: Optional[str] = None
    gcp_project: Optional[str] = None
    gcp_credentials_file: Optional[str] = None
    
    # Azure Blob Storage
    azure_container: Optional[str] = None
    azure_account_name: Optional[str] = None
    azure_account_key: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return asdict(self)


@dataclass
class BackupConfig:
    """Configuration for backup operations."""
    
    backup_type: str  # full, incremental, differential
    compress: bool = True
    compression_level: int = 6  # 1-9, where 9 is maximum compression
    retention_days: int = 30
    chunk_size_mb: int = 100  # For large database handling
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return asdict(self)


class Config:
    """
    Main configuration class that manages all settings.
    
    This class can load configuration from:
    - Environment variables
    - JSON files
    - YAML files
    - Command-line arguments
    """
    
    def __init__(self):
        """Initialize empty configuration."""
        self.database: Optional[DatabaseConfig] = None
        self.storage: Optional[StorageConfig] = None
        self.backup: Optional[BackupConfig] = None
        self.log_file: Optional[str] = None
        self.betterstack_token: Optional[str] = None
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'Config':
        """
        Create configuration from dictionary.
        
        Args:
            config_dict: Dictionary containing configuration
            
        Returns:
            Config instance
        """
        config = cls()
        
        # Load database config
        if 'database' in config_dict:
            db_conf = config_dict['database']
            config.database = DatabaseConfig(**db_conf)
        
        # Load storage config
        if 'storage' in config_dict:
            storage_conf = config_dict['storage']
            config.storage = StorageConfig(**storage_conf)
        
        # Load backup config
        if 'backup' in config_dict:
            backup_conf = config_dict['backup']
            config.backup = BackupConfig(**backup_conf)
        
        # Load logging config
        config.log_file = config_dict.get('log_file')
        config.betterstack_token = config_dict.get('betterstack_token')
        
        return config
    
    @classmethod
    def from_file(cls, file_path: str) -> 'Config':
        """
        Load configuration from JSON or YAML file.
        
        Args:
            file_path: Path to configuration file
            
        Returns:
            Config instance
            
        Raises:
            FileNotFoundError: If config file doesn't exist
            ValueError: If file format is not supported
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Config file not found: {file_path}")
        
        # Determine file type by extension
        _, ext = os.path.splitext(file_path)
        
        with open(file_path, 'r') as f:
            if ext in ['.json']:
                config_dict = json.load(f)
            elif ext in ['.yaml', '.yml']:
                config_dict = yaml.safe_load(f)
            else:
                raise ValueError(f"Unsupported config file format: {ext}")
        
        logger.info(f"Loaded configuration from {file_path}")
        return cls.from_dict(config_dict)
    
    @classmethod
    def from_env(cls) -> 'Config':
        """
        Load configuration from environment variables.
        
        Environment variables:
        - DB_TYPE, DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME
        - STORAGE_TYPE, STORAGE_PATH
        - BACKUP_TYPE, BACKUP_COMPRESS
        - LOG_FILE, BETTERSTACK_TOKEN
        
        Returns:
            Config instance
        """
        config = cls()
        
        # Database config from environment
        if os.getenv('DB_TYPE'):
            config.database = DatabaseConfig(
                db_type=os.getenv('DB_TYPE', 'mysql'),
                host=os.getenv('DB_HOST', 'localhost'),
                port=int(os.getenv('DB_PORT', '3306')),
                username=os.getenv('DB_USER', 'root'),
                password=os.getenv('DB_PASSWORD', ''),
                database=os.getenv('DB_NAME', 'test')
            )
        
        # Storage config from environment
        if os.getenv('STORAGE_TYPE'):
            config.storage = StorageConfig(
                storage_type=os.getenv('STORAGE_TYPE', 'local'),
                local_path=os.getenv('STORAGE_PATH', './backups'),
                s3_bucket=os.getenv('S3_BUCKET'),
                s3_region=os.getenv('S3_REGION'),
                aws_access_key=os.getenv('AWS_ACCESS_KEY'),
                aws_secret_key=os.getenv('AWS_SECRET_KEY'),
                gcp_bucket=os.getenv('GCP_BUCKET'),
                gcp_project=os.getenv('GCP_PROJECT'),
                gcp_credentials_file=os.getenv('GCP_CREDENTIALS_FILE'),
                azure_container=os.getenv('AZURE_CONTAINER'),
                azure_account_name=os.getenv('AZURE_ACCOUNT_NAME'),
                azure_account_key=os.getenv('AZURE_ACCOUNT_KEY')
            )
        
        # Backup config from environment
        if os.getenv('BACKUP_TYPE'):
            config.backup = BackupConfig(
                backup_type=os.getenv('BACKUP_TYPE', 'full'),
                compress=os.getenv('BACKUP_COMPRESS', 'true').lower() == 'true',
                compression_level=int(os.getenv('BACKUP_COMPRESSION_LEVEL', '6')),
                retention_days=int(os.getenv('BACKUP_RETENTION_DAYS', '30')),
                chunk_size_mb=int(os.getenv('BACKUP_CHUNK_SIZE_MB', '100'))
            )
        
        # Logging config
        config.log_file = os.getenv('LOG_FILE')
        config.betterstack_token = os.getenv('BETTERSTACK_TOKEN')
        
        logger.info("Loaded configuration from environment variables")
        return config
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert entire configuration to dictionary."""
        return {
            'database': self.database.to_dict() if self.database else None,
            'storage': self.storage.to_dict() if self.storage else None,
            'backup': self.backup.to_dict() if self.backup else None,
            'log_file': self.log_file,
            'betterstack_token': self.betterstack_token
        }
    
    def validate(self) -> bool:
        """
        Validate the configuration.
        
        Returns:
            True if configuration is valid
            
        Raises:
            ValueError: If configuration is invalid
        """
        # Validate database config
        if not self.database:
            raise ValueError("Database configuration is required")
        
        valid_db_types = ['mysql', 'postgresql', 'mongodb']
        if self.database.db_type not in valid_db_types:
            raise ValueError(
                f"Invalid database type: {self.database.db_type}. "
                f"Must be one of: {', '.join(valid_db_types)}"
            )
        
        # Validate storage config
        if not self.storage:
            raise ValueError("Storage configuration is required")
        
        valid_storage_types = ['local', 's3', 'gcp', 'azure']
        if self.storage.storage_type not in valid_storage_types:
            raise ValueError(
                f"Invalid storage type: {self.storage.storage_type}. "
                f"Must be one of: {', '.join(valid_storage_types)}"
            )
        
        # Validate storage-specific settings
        if self.storage.storage_type == 'local' and not self.storage.local_path:
            raise ValueError("Local storage requires local_path")
        elif self.storage.storage_type == 's3' and not self.storage.s3_bucket:
            raise ValueError("S3 storage requires s3_bucket")
        elif self.storage.storage_type == 'gcp' and not self.storage.gcp_bucket:
            raise ValueError("GCP storage requires gcp_bucket")
        elif self.storage.storage_type == 'azure' and not self.storage.azure_container:
            raise ValueError("Azure storage requires azure_container")
        
        # Validate backup config
        if self.backup:
            valid_backup_types = ['full', 'incremental', 'differential']
            if self.backup.backup_type not in valid_backup_types:
                raise ValueError(
                    f"Invalid backup type: {self.backup.backup_type}. "
                    f"Must be one of: {', '.join(valid_backup_types)}"
                )
        
        logger.info("Configuration validated successfully")
        return True
