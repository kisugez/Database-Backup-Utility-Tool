"""
Factory for creating database connectors.

This module provides a factory function to create the appropriate database
connector based on configuration.
"""

from db_backup_utility.core.config import DatabaseConfig
from db_backup_utility.databases.base import DatabaseConnector
from db_backup_utility.databases.mysql_connector import MySQLConnector
from db_backup_utility.databases.postgresql_connector import PostgreSQLConnector
from db_backup_utility.databases.mongodb_connector import MongoDBConnector
from db_backup_utility.core.logger import get_logger

logger = get_logger(__name__)


def create_connector(config: DatabaseConfig) -> DatabaseConnector:
    """
    Create appropriate database connector based on configuration.
    
    Args:
        config: Database configuration
        
    Returns:
        DatabaseConnector instance for the specified database type
        
    Raises:
        ValueError: If database type is not supported
    """
    connectors = {
        'mysql': MySQLConnector,
        'postgresql': PostgreSQLConnector,
        'mongodb': MongoDBConnector
    }
    
    db_type = config.db_type.lower()
    
    if db_type not in connectors:
        raise ValueError(
            f"Unsupported database type: {db_type}. "
            f"Supported types: {', '.join(connectors.keys())}"
        )
    
    logger.info(f"Creating {db_type} connector")
    return connectors[db_type](config)
