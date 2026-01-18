"""
MySQL database connector.

This module provides MySQL-specific database operations.
"""

import subprocess
import os
from typing import List, Optional
import pymysql
from db_backup_utility.databases.base import DatabaseConnector
from db_backup_utility.core.config import DatabaseConfig


class MySQLConnector(DatabaseConnector):
    """MySQL database connector implementation."""
    
    def __init__(self, config: DatabaseConfig):
        """
        Initialize MySQL connector.
        
        Args:
            config: Database configuration
        """
        super().__init__(config)
        self.connection: Optional[pymysql.Connection] = None
    
    def connect(self) -> bool:
        """
        Establish connection to MySQL database.
        
        Returns:
            True if connection successful
            
        Raises:
            Exception: If connection fails
        """
        try:
            self.logger.info(f"Connecting to MySQL database: {self.config.database}")
            self.connection = pymysql.connect(
                host=self.config.host,
                port=self.config.port,
                user=self.config.username,
                password=self.config.password,
                database=self.config.database,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            self.logger.info("MySQL connection established successfully")
            return True
        except Exception as e:
            self.logger.error(f"Failed to connect to MySQL: {e}")
            raise
    
    def disconnect(self):
        """Close MySQL connection."""
        if self.connection:
            self.connection.close()
            self.logger.info("MySQL connection closed")
    
    def test_connection(self) -> bool:
        """
        Test MySQL database connection.
        
        Returns:
            True if connection test passed
        """
        try:
            if not self.connection:
                self.connect()
            
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                
            self.logger.info("MySQL connection test passed")
            return True
        except Exception as e:
            self.logger.error(f"MySQL connection test failed: {e}")
            return False
    
    def get_database_size(self) -> int:
        """
        Get MySQL database size in bytes.
        
        Returns:
            Database size in bytes
        """
        try:
            query = """
                SELECT SUM(data_length + index_length) as size
                FROM information_schema.tables
                WHERE table_schema = %s
            """
            with self.connection.cursor() as cursor:
                cursor.execute(query, (self.config.database,))
                result = cursor.fetchone()
                size = result['size'] if result['size'] else 0
            
            self.logger.info(f"MySQL database size: {size} bytes")
            return int(size)
        except Exception as e:
            self.logger.error(f"Failed to get database size: {e}")
            return 0
    
    def get_tables(self) -> List[str]:
        """
        Get list of tables in MySQL database.
        
        Returns:
            List of table names
        """
        try:
            query = "SHOW TABLES"
            with self.connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                # Extract table names from results
                tables = [list(row.values())[0] for row in results]
            
            self.logger.info(f"Found {len(tables)} tables in database")
            return tables
        except Exception as e:
            self.logger.error(f"Failed to get tables: {e}")
            return []
    
    def backup_full(self, output_path: str) -> bool:
        """
        Perform full MySQL database backup using mysqldump.
        
        Args:
            output_path: Path where backup file should be saved
            
        Returns:
            True if backup successful
        """
        try:
            self.logger.info(f"Starting full MySQL backup to {output_path}")
            
            # Build mysqldump command
            cmd = [
                'mysqldump',
                f'--host={self.config.host}',
                f'--port={self.config.port}',
                f'--user={self.config.username}',
                f'--password={self.config.password}',
                '--single-transaction',
                '--quick',
                '--lock-tables=false',
                self.config.database
            ]
            
            # Execute mysqldump and save to file
            with open(output_path, 'w') as f:
                result = subprocess.run(
                    cmd,
                    stdout=f,
                    stderr=subprocess.PIPE,
                    text=True
                )
            
            if result.returncode != 0:
                self.logger.error(f"mysqldump failed: {result.stderr}")
                return False
            
            self.logger.info(f"MySQL backup completed successfully: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"MySQL backup failed: {e}")
            return False
    
    def backup_table(self, table_name: str, output_path: str) -> bool:
        """
        Backup a specific MySQL table.
        
        Args:
            table_name: Name of table to backup
            output_path: Path where backup file should be saved
            
        Returns:
            True if backup successful
        """
        try:
            self.logger.info(f"Starting MySQL table backup: {table_name}")
            
            # Build mysqldump command for specific table
            cmd = [
                'mysqldump',
                f'--host={self.config.host}',
                f'--port={self.config.port}',
                f'--user={self.config.username}',
                f'--password={self.config.password}',
                '--single-transaction',
                '--quick',
                self.config.database,
                table_name
            ]
            
            # Execute mysqldump
            with open(output_path, 'w') as f:
                result = subprocess.run(
                    cmd,
                    stdout=f,
                    stderr=subprocess.PIPE,
                    text=True
                )
            
            if result.returncode != 0:
                self.logger.error(f"mysqldump failed: {result.stderr}")
                return False
            
            self.logger.info(f"MySQL table backup completed: {table_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"MySQL table backup failed: {e}")
            return False
    
    def restore_full(self, backup_path: str) -> bool:
        """
        Restore full MySQL database from backup.
        
        Args:
            backup_path: Path to backup file
            
        Returns:
            True if restore successful
        """
        try:
            self.logger.info(f"Starting MySQL restore from {backup_path}")
            
            # Build mysql command
            cmd = [
                'mysql',
                f'--host={self.config.host}',
                f'--port={self.config.port}',
                f'--user={self.config.username}',
                f'--password={self.config.password}',
                self.config.database
            ]
            
            # Execute mysql with backup file as input
            with open(backup_path, 'r') as f:
                result = subprocess.run(
                    cmd,
                    stdin=f,
                    stderr=subprocess.PIPE,
                    text=True
                )
            
            if result.returncode != 0:
                self.logger.error(f"MySQL restore failed: {result.stderr}")
                return False
            
            self.logger.info("MySQL restore completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"MySQL restore failed: {e}")
            return False
    
    def restore_table(self, table_name: str, backup_path: str) -> bool:
        """
        Restore a specific MySQL table from backup.
        
        Args:
            table_name: Name of table to restore
            backup_path: Path to backup file
            
        Returns:
            True if restore successful
        """
        try:
            self.logger.info(f"Starting MySQL table restore: {table_name}")
            
            # For table restore, we use the same process as full restore
            # The backup file should only contain the specific table
            return self.restore_full(backup_path)
            
        except Exception as e:
            self.logger.error(f"MySQL table restore failed: {e}")
            return False
