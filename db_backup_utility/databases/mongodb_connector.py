"""
MongoDB database connector.

This module provides MongoDB-specific database operations.
"""

import subprocess
import os
from typing import List, Optional
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, PyMongoError
from db_backup_utility.databases.base import DatabaseConnector
from db_backup_utility.core.config import DatabaseConfig


class MongoDBConnector(DatabaseConnector):
    """MongoDB database connector implementation."""
    
    def __init__(self, config: DatabaseConfig):
        """
        Initialize MongoDB connector.
        
        Args:
            config: Database configuration
        """
        super().__init__(config)
        self.client: Optional[MongoClient] = None
        self.db = None
    
    def connect(self) -> bool:
        """
        Establish connection to MongoDB database.
        
        Returns:
            True if connection successful
            
        Raises:
            Exception: If connection fails
        """
        try:
            self.logger.info(f"Connecting to MongoDB database: {self.config.database}")
            
            # Build connection URI
            if self.config.username and self.config.password:
                uri = (
                    f"mongodb://{self.config.username}:{self.config.password}"
                    f"@{self.config.host}:{self.config.port}/{self.config.database}"
                )
            else:
                uri = f"mongodb://{self.config.host}:{self.config.port}/"
            
            self.client = MongoClient(
                uri,
                serverSelectionTimeoutMS=5000
            )
            self.db = self.client[self.config.database]
            
            # Test connection
            self.client.admin.command('ping')
            
            self.logger.info("MongoDB connection established successfully")
            return True
        except Exception as e:
            self.logger.error(f"Failed to connect to MongoDB: {e}")
            raise
    
    def disconnect(self):
        """Close MongoDB connection."""
        if self.client:
            self.client.close()
            self.logger.info("MongoDB connection closed")
    
    def test_connection(self) -> bool:
        """
        Test MongoDB database connection.
        
        Returns:
            True if connection test passed
        """
        try:
            if not self.client:
                self.connect()
            
            # Ping the database
            self.client.admin.command('ping')
            
            self.logger.info("MongoDB connection test passed")
            return True
        except Exception as e:
            self.logger.error(f"MongoDB connection test failed: {e}")
            return False
    
    def get_database_size(self) -> int:
        """
        Get MongoDB database size in bytes.
        
        Returns:
            Database size in bytes
        """
        try:
            stats = self.db.command('dbStats')
            size = stats.get('dataSize', 0)
            
            self.logger.info(f"MongoDB database size: {size} bytes")
            return int(size)
        except Exception as e:
            self.logger.error(f"Failed to get database size: {e}")
            return 0
    
    def get_tables(self) -> List[str]:
        """
        Get list of collections in MongoDB database.
        
        Returns:
            List of collection names
        """
        try:
            collections = self.db.list_collection_names()
            
            self.logger.info(f"Found {len(collections)} collections in database")
            return collections
        except Exception as e:
            self.logger.error(f"Failed to get collections: {e}")
            return []
    
    def backup_full(self, output_path: str) -> bool:
        """
        Perform full MongoDB database backup using mongodump.
        
        Args:
            output_path: Path where backup should be saved (directory)
            
        Returns:
            True if backup successful
        """
        try:
            self.logger.info(f"Starting full MongoDB backup to {output_path}")
            
            # Ensure output directory exists
            os.makedirs(output_path, exist_ok=True)
            
            # Build mongodump command
            cmd = [
                'mongodump',
                f'--host={self.config.host}',
                f'--port={self.config.port}',
                f'--db={self.config.database}',
                f'--out={output_path}',
                '--gzip'
            ]
            
            # Add authentication if provided
            if self.config.username:
                cmd.extend([
                    f'--username={self.config.username}',
                    f'--password={self.config.password}',
                    f'--authenticationDatabase=admin'
                ])
            
            # Execute mongodump
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                self.logger.error(f"mongodump failed: {result.stderr}")
                return False
            
            self.logger.info(f"MongoDB backup completed successfully: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"MongoDB backup failed: {e}")
            return False
    
    def backup_table(self, table_name: str, output_path: str) -> bool:
        """
        Backup a specific MongoDB collection.
        
        Args:
            table_name: Name of collection to backup
            output_path: Path where backup should be saved (directory)
            
        Returns:
            True if backup successful
        """
        try:
            self.logger.info(f"Starting MongoDB collection backup: {table_name}")
            
            # Ensure output directory exists
            os.makedirs(output_path, exist_ok=True)
            
            # Build mongodump command for specific collection
            cmd = [
                'mongodump',
                f'--host={self.config.host}',
                f'--port={self.config.port}',
                f'--db={self.config.database}',
                f'--collection={table_name}',
                f'--out={output_path}',
                '--gzip'
            ]
            
            # Add authentication if provided
            if self.config.username:
                cmd.extend([
                    f'--username={self.config.username}',
                    f'--password={self.config.password}',
                    f'--authenticationDatabase=admin'
                ])
            
            # Execute mongodump
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                self.logger.error(f"mongodump failed: {result.stderr}")
                return False
            
            self.logger.info(f"MongoDB collection backup completed: {table_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"MongoDB collection backup failed: {e}")
            return False
    
    def restore_full(self, backup_path: str) -> bool:
        """
        Restore full MongoDB database from backup.
        
        Args:
            backup_path: Path to backup directory
            
        Returns:
            True if restore successful
        """
        try:
            self.logger.info(f"Starting MongoDB restore from {backup_path}")
            
            # Build mongorestore command
            # The backup path should point to the directory containing the database backup
            db_backup_path = os.path.join(backup_path, self.config.database)
            
            cmd = [
                'mongorestore',
                f'--host={self.config.host}',
                f'--port={self.config.port}',
                f'--db={self.config.database}',
                '--gzip',
                '--drop',  # Drop collections before restoring
                db_backup_path
            ]
            
            # Add authentication if provided
            if self.config.username:
                cmd.extend([
                    f'--username={self.config.username}',
                    f'--password={self.config.password}',
                    f'--authenticationDatabase=admin'
                ])
            
            # Execute mongorestore
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                self.logger.error(f"mongorestore failed: {result.stderr}")
                return False
            
            self.logger.info("MongoDB restore completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"MongoDB restore failed: {e}")
            return False
    
    def restore_table(self, table_name: str, backup_path: str) -> bool:
        """
        Restore a specific MongoDB collection from backup.
        
        Args:
            table_name: Name of collection to restore
            backup_path: Path to backup directory
            
        Returns:
            True if restore successful
        """
        try:
            self.logger.info(f"Starting MongoDB collection restore: {table_name}")
            
            # Build mongorestore command for specific collection
            # Find the collection backup file
            db_backup_path = os.path.join(backup_path, self.config.database)
            collection_file = os.path.join(db_backup_path, f"{table_name}.bson.gz")
            
            if not os.path.exists(collection_file):
                collection_file = os.path.join(db_backup_path, f"{table_name}.bson")
            
            cmd = [
                'mongorestore',
                f'--host={self.config.host}',
                f'--port={self.config.port}',
                f'--db={self.config.database}',
                f'--collection={table_name}',
                '--drop',
                collection_file
            ]
            
            # Add authentication if provided
            if self.config.username:
                cmd.extend([
                    f'--username={self.config.username}',
                    f'--password={self.config.password}',
                    f'--authenticationDatabase=admin'
                ])
            
            # Add gzip flag if file is compressed
            if collection_file.endswith('.gz'):
                cmd.insert(-1, '--gzip')
            
            # Execute mongorestore
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                self.logger.error(f"mongorestore failed: {result.stderr}")
                return False
            
            self.logger.info(f"MongoDB collection restore completed: {table_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"MongoDB collection restore failed: {e}")
            return False
