"""
PostgreSQL database connector.

This module provides PostgreSQL-specific database operations.
"""

import subprocess
import os
from typing import List, Optional
import psycopg2
from psycopg2 import sql
from db_backup_utility.databases.base import DatabaseConnector
from db_backup_utility.core.config import DatabaseConfig


class PostgreSQLConnector(DatabaseConnector):
    """PostgreSQL database connector implementation."""
    
    def __init__(self, config: DatabaseConfig):
        """
        Initialize PostgreSQL connector.
        
        Args:
            config: Database configuration
        """
        super().__init__(config)
        self.connection: Optional[psycopg2.extensions.connection] = None
    
    def connect(self) -> bool:
        """
        Establish connection to PostgreSQL database.
        
        Returns:
            True if connection successful
            
        Raises:
            Exception: If connection fails
        """
        try:
            self.logger.info(f"Connecting to PostgreSQL database: {self.config.database}")
            self.connection = psycopg2.connect(
                host=self.config.host,
                port=self.config.port,
                user=self.config.username,
                password=self.config.password,
                database=self.config.database
            )
            self.logger.info("PostgreSQL connection established successfully")
            return True
        except Exception as e:
            self.logger.error(f"Failed to connect to PostgreSQL: {e}")
            raise
    
    def disconnect(self):
        """Close PostgreSQL connection."""
        if self.connection:
            self.connection.close()
            self.logger.info("PostgreSQL connection closed")
    
    def test_connection(self) -> bool:
        """
        Test PostgreSQL database connection.
        
        Returns:
            True if connection test passed
        """
        try:
            if not self.connection:
                self.connect()
            
            cursor = self.connection.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            
            self.logger.info("PostgreSQL connection test passed")
            return True
        except Exception as e:
            self.logger.error(f"PostgreSQL connection test failed: {e}")
            return False
    
    def get_database_size(self) -> int:
        """
        Get PostgreSQL database size in bytes.
        
        Returns:
            Database size in bytes
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "SELECT pg_database_size(%s)",
                (self.config.database,)
            )
            size = cursor.fetchone()[0]
            cursor.close()
            
            self.logger.info(f"PostgreSQL database size: {size} bytes")
            return int(size)
        except Exception as e:
            self.logger.error(f"Failed to get database size: {e}")
            return 0
    
    def get_tables(self) -> List[str]:
        """
        Get list of tables in PostgreSQL database.
        
        Returns:
            List of table names
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT tablename FROM pg_tables
                WHERE schemaname = 'public'
            """)
            tables = [row[0] for row in cursor.fetchall()]
            cursor.close()
            
            self.logger.info(f"Found {len(tables)} tables in database")
            return tables
        except Exception as e:
            self.logger.error(f"Failed to get tables: {e}")
            return []
    
    def backup_full(self, output_path: str) -> bool:
        """
        Perform full PostgreSQL database backup using pg_dump.
        
        Args:
            output_path: Path where backup file should be saved
            
        Returns:
            True if backup successful
        """
        try:
            self.logger.info(f"Starting full PostgreSQL backup to {output_path}")
            
            # Set environment variable for password
            env = os.environ.copy()
            env['PGPASSWORD'] = self.config.password
            
            # Build pg_dump command
            cmd = [
                'pg_dump',
                f'--host={self.config.host}',
                f'--port={self.config.port}',
                f'--username={self.config.username}',
                '--format=custom',  # Custom format for better compression
                '--verbose',
                self.config.database
            ]
            
            # Execute pg_dump and save to file
            with open(output_path, 'wb') as f:
                result = subprocess.run(
                    cmd,
                    stdout=f,
                    stderr=subprocess.PIPE,
                    env=env
                )
            
            if result.returncode != 0:
                self.logger.error(f"pg_dump failed: {result.stderr.decode()}")
                return False
            
            self.logger.info(f"PostgreSQL backup completed successfully: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"PostgreSQL backup failed: {e}")
            return False
    
    def backup_table(self, table_name: str, output_path: str) -> bool:
        """
        Backup a specific PostgreSQL table.
        
        Args:
            table_name: Name of table to backup
            output_path: Path where backup file should be saved
            
        Returns:
            True if backup successful
        """
        try:
            self.logger.info(f"Starting PostgreSQL table backup: {table_name}")
            
            # Set environment variable for password
            env = os.environ.copy()
            env['PGPASSWORD'] = self.config.password
            
            # Build pg_dump command for specific table
            cmd = [
                'pg_dump',
                f'--host={self.config.host}',
                f'--port={self.config.port}',
                f'--username={self.config.username}',
                '--format=custom',
                '--verbose',
                f'--table={table_name}',
                self.config.database
            ]
            
            # Execute pg_dump
            with open(output_path, 'wb') as f:
                result = subprocess.run(
                    cmd,
                    stdout=f,
                    stderr=subprocess.PIPE,
                    env=env
                )
            
            if result.returncode != 0:
                self.logger.error(f"pg_dump failed: {result.stderr.decode()}")
                return False
            
            self.logger.info(f"PostgreSQL table backup completed: {table_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"PostgreSQL table backup failed: {e}")
            return False
    
    def restore_full(self, backup_path: str) -> bool:
        """
        Restore full PostgreSQL database from backup.
        
        Args:
            backup_path: Path to backup file
            
        Returns:
            True if restore successful
        """
        try:
            self.logger.info(f"Starting PostgreSQL restore from {backup_path}")
            
            # Set environment variable for password
            env = os.environ.copy()
            env['PGPASSWORD'] = self.config.password
            
            # Build pg_restore command
            cmd = [
                'pg_restore',
                f'--host={self.config.host}',
                f'--port={self.config.port}',
                f'--username={self.config.username}',
                '--dbname=' + self.config.database,
                '--verbose',
                '--clean',  # Clean (drop) database objects before recreating
                '--if-exists',  # Use IF EXISTS when dropping objects
                backup_path
            ]
            
            # Execute pg_restore
            result = subprocess.run(
                cmd,
                stderr=subprocess.PIPE,
                env=env
            )
            
            if result.returncode != 0:
                # pg_restore may return non-zero even on success (warnings)
                stderr = result.stderr.decode()
                if 'ERROR' in stderr:
                    self.logger.error(f"PostgreSQL restore failed: {stderr}")
                    return False
                else:
                    self.logger.warning(f"PostgreSQL restore completed with warnings: {stderr}")
            
            self.logger.info("PostgreSQL restore completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"PostgreSQL restore failed: {e}")
            return False
    
    def restore_table(self, table_name: str, backup_path: str) -> bool:
        """
        Restore a specific PostgreSQL table from backup.
        
        Args:
            table_name: Name of table to restore
            backup_path: Path to backup file
            
        Returns:
            True if restore successful
        """
        try:
            self.logger.info(f"Starting PostgreSQL table restore: {table_name}")
            
            # Set environment variable for password
            env = os.environ.copy()
            env['PGPASSWORD'] = self.config.password
            
            # Build pg_restore command for specific table
            cmd = [
                'pg_restore',
                f'--host={self.config.host}',
                f'--port={self.config.port}',
                f'--username={self.config.username}',
                '--dbname=' + self.config.database,
                '--verbose',
                '--clean',
                '--if-exists',
                f'--table={table_name}',
                backup_path
            ]
            
            # Execute pg_restore
            result = subprocess.run(
                cmd,
                stderr=subprocess.PIPE,
                env=env
            )
            
            if result.returncode != 0:
                stderr = result.stderr.decode()
                if 'ERROR' in stderr:
                    self.logger.error(f"PostgreSQL table restore failed: {stderr}")
                    return False
            
            self.logger.info(f"PostgreSQL table restore completed: {table_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"PostgreSQL table restore failed: {e}")
            return False
