"""
Database Backup Utility - A comprehensive CLI tool for database backup and restore.

This package provides functionality for backing up and restoring MySQL, PostgreSQL,
and MongoDB databases with support for full, incremental, and differential backups.
It also supports multiple storage backends including local storage and cloud providers.
"""

__version__ = "1.0.0"
__author__ = "Database Backup Utility Team"

from db_backup_utility.core.logger import setup_logger

# Initialize default logger
logger = setup_logger()
