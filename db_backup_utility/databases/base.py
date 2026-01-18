"""
Base database connector interface.

This module defines the abstract base class for all database connectors.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from db_backup_utility.core.config import DatabaseConfig
from db_backup_utility.core.logger import get_logger

logger = get_logger(__name__)


class DatabaseConnector(ABC):
    """
    Abstract base class for database connectors.
    
    All database-specific connectors must implement this interface.
    """
    
    def __init__(self, config: DatabaseConfig):
        """
        Initialize database connector.
        
        Args:
            config: Database configuration object
        """
        self.config = config
        self.connection = None
        self.logger = get_logger(self.__class__.__name__)
    
    @abstractmethod
    def connect(self) -> bool:
        """
        Establish connection to the database.
        
        Returns:
            True if connection successful, False otherwise
        """
        pass
    
    @abstractmethod
    def disconnect(self):
        """Close the database connection."""
        pass
    
    @abstractmethod
    def test_connection(self) -> bool:
        """
        Test the database connection.
        
        Returns:
            True if connection test passed, False otherwise
        """
        pass
    
    @abstractmethod
    def get_database_size(self) -> int:
        """
        Get the size of the database in bytes.
        
        Returns:
            Database size in bytes
        """
        pass
    
    @abstractmethod
    def get_tables(self) -> list:
        """
        Get list of tables/collections in the database.
        
        Returns:
            List of table/collection names
        """
        pass
    
    @abstractmethod
    def backup_full(self, output_path: str) -> bool:
        """
        Perform a full database backup.
        
        Args:
            output_path: Path where backup file should be saved
            
        Returns:
            True if backup successful, False otherwise
        """
        pass
    
    @abstractmethod
    def backup_table(self, table_name: str, output_path: str) -> bool:
        """
        Backup a specific table/collection.
        
        Args:
            table_name: Name of table/collection to backup
            output_path: Path where backup file should be saved
            
        Returns:
            True if backup successful, False otherwise
        """
        pass
    
    @abstractmethod
    def restore_full(self, backup_path: str) -> bool:
        """
        Restore a full database backup.
        
        Args:
            backup_path: Path to backup file
            
        Returns:
            True if restore successful, False otherwise
        """
        pass
    
    @abstractmethod
    def restore_table(self, table_name: str, backup_path: str) -> bool:
        """
        Restore a specific table/collection.
        
        Args:
            table_name: Name of table/collection to restore
            backup_path: Path to backup file
            
        Returns:
            True if restore successful, False otherwise
        """
        pass
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
