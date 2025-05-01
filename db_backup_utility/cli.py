"""
Command-line interface for Database Backup Utility.

This module provides the main CLI commands for backup and restore operations.
"""

import sys
import click
import os
from db_backup_utility.core.config import Config, DatabaseConfig, StorageConfig, BackupConfig
from db_backup_utility.core.logger import setup_logger
from db_backup_utility.backup.manager import BackupManager
from db_backup_utility.restore.manager import RestoreManager


@click.group()
@click.option('--config', '-c', type=click.Path(exists=True), help='Path to configuration file')
@click.option('--log-level', type=click.Choice(['DEBUG', 'INFO', 'WARNING', 'ERROR']), default='INFO', help='Logging level')
@click.option('--log-file', type=click.Path(), help='Path to log file')
@click.pass_context
def cli(ctx, config, log_level, log_file):
    """
    Database Backup Utility - A comprehensive CLI tool for database backup and restore.
    
    Supports MySQL, PostgreSQL, and MongoDB with multiple storage backends.
    """
    ctx.ensure_object(dict)
    
    # Set up logging
    import logging
    level = getattr(logging, log_level)
    logger = setup_logger(level=level, log_file=log_file)
    
    # Load configuration if provided
    if config:
        try:
            ctx.obj['config'] = Config.from_file(config)
            logger.info(f"Configuration loaded from {config}")
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            sys.exit(1)
    else:
        ctx.obj['config'] = None


@cli.command()
@click.option('--db-type', type=click.Choice(['mysql', 'postgresql', 'mongodb']), required=True, help='Database type')
@click.option('--host', default='localhost', help='Database host')
@click.option('--port', type=int, help='Database port')
@click.option('--username', '-u', required=True, help='Database username')
@click.option('--password', '-p', required=True, help='Database password')
@click.option('--database', '-d', required=True, help='Database name')
@click.option('--backup-type', type=click.Choice(['full', 'incremental', 'differential']), default='full', help='Backup type')
@click.option('--storage-type', type=click.Choice(['local', 's3', 'gcp', 'azure']), default='local', help='Storage type')
@click.option('--storage-path', help='Local storage path or cloud bucket/container name')
@click.option('--compress/--no-compress', default=True, help='Compress backup files')
@click.option('--table', help='Specific table/collection to backup')
@click.option('--aws-access-key', help='AWS access key (for S3)')
@click.option('--aws-secret-key', help='AWS secret key (for S3)')
@click.option('--s3-region', help='AWS S3 region')
@click.option('--gcp-credentials', help='GCP credentials file path')
@click.option('--gcp-project', help='GCP project ID')
@click.option('--azure-account-name', help='Azure storage account name')
@click.option('--azure-account-key', help='Azure storage account key')
@click.pass_context
def backup(ctx, **kwargs):
    """
    Perform a database backup.
    
    Examples:
    
      # MySQL backup to local storage
      dbbackup backup --db-type mysql --host localhost --port 3306 \\
        --username root --password secret --database mydb \\
        --storage-path ./backups
    
      # PostgreSQL backup to S3
      dbbackup backup --db-type postgresql --host localhost --port 5432 \\
        --username postgres --password secret --database mydb \\
        --storage-type s3 --storage-path my-backup-bucket \\
        --aws-access-key KEY --aws-secret-key SECRET
    
      # MongoDB collection backup
      dbbackup backup --db-type mongodb --host localhost --port 27017 \\
        --username admin --password secret --database mydb \\
        --table my_collection --storage-path ./backups
    """
    # Get or create config
    config = ctx.obj.get('config')
    
    if not config:
        # Build config from CLI arguments
        config = _build_config_from_args(kwargs)
    
    try:
        # Validate configuration
        config.validate()
        
        # Create backup manager
        backup_mgr = BackupManager(config)
        
        # Initialize
        if not backup_mgr.initialize():
            click.echo("❌ Failed to initialize backup manager", err=True)
            sys.exit(1)
        
        # Show database info
        db_info = backup_mgr.get_database_info()
        if db_info:
            click.echo(f"\n📊 Database Information:")
            click.echo(f"   Type: {db_info['type']}")
            click.echo(f"   Name: {db_info['database']}")
            click.echo(f"   Size: {db_info['size_formatted']}")
            click.echo(f"   Tables/Collections: {db_info['table_count']}")
        
        # Perform backup
        click.echo(f"\n🔄 Starting {kwargs['backup_type']} backup...")
        
        if kwargs['backup_type'] == 'full':
            success = backup_mgr.backup_full(table_name=kwargs.get('table'))
        elif kwargs['backup_type'] == 'incremental':
            success = backup_mgr.backup_incremental()
        else:  # differential
            success = backup_mgr.backup_differential()
        
        if success:
            click.echo("✅ Backup completed successfully!")
            sys.exit(0)
        else:
            click.echo("❌ Backup failed!", err=True)
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--db-type', type=click.Choice(['mysql', 'postgresql', 'mongodb']), required=True, help='Database type')
@click.option('--host', default='localhost', help='Database host')
@click.option('--port', type=int, help='Database port')
@click.option('--username', '-u', required=True, help='Database username')
@click.option('--password', '-p', required=True, help='Database password')
@click.option('--database', '-d', required=True, help='Database name')
@click.option('--backup-file', required=True, help='Backup file name or path')
@click.option('--storage-type', type=click.Choice(['local', 's3', 'gcp', 'azure']), default='local', help='Storage type')
@click.option('--storage-path', help='Local storage path or cloud bucket/container name')
@click.option('--local-file', is_flag=True, help='Backup file is a local file (not in storage)')
@click.option('--table', help='Specific table/collection to restore')
@click.option('--aws-access-key', help='AWS access key (for S3)')
@click.option('--aws-secret-key', help='AWS secret key (for S3)')
@click.option('--s3-region', help='AWS S3 region')
@click.option('--gcp-credentials', help='GCP credentials file path')
@click.option('--gcp-project', help='GCP project ID')
@click.option('--azure-account-name', help='Azure storage account name')
@click.option('--azure-account-key', help='Azure storage account key')
@click.pass_context
def restore(ctx, **kwargs):
    """
    Restore a database from backup.
    
    Examples:
    
      # Restore MySQL from local backup
      dbbackup restore --db-type mysql --host localhost --port 3306 \\
        --username root --password secret --database mydb \\
        --backup-file mydb_full_20240118_120000.sql.gz \\
        --storage-path ./backups
    
      # Restore PostgreSQL from S3
      dbbackup restore --db-type postgresql --host localhost --port 5432 \\
        --username postgres --password secret --database mydb \\
        --backup-file mydb_full_20240118_120000.dump.gz \\
        --storage-type s3 --storage-path my-backup-bucket \\
        --aws-access-key KEY --aws-secret-key SECRET
    
      # Restore specific table from local file
      dbbackup restore --db-type mysql --host localhost --port 3306 \\
        --username root --password secret --database mydb \\
        --backup-file /path/to/backup.sql.gz --local-file \\
        --table users
    """
    # Get or create config
    config = ctx.obj.get('config')
    
    if not config:
        # Build config from CLI arguments
        config = _build_config_from_args(kwargs)
    
    try:
        # Validate configuration
        config.validate()
        
        # Create restore manager
        restore_mgr = RestoreManager(config)
        
        # Initialize
        if not restore_mgr.initialize():
            click.echo("❌ Failed to initialize restore manager", err=True)
            sys.exit(1)
        
        # Perform restore
        click.echo(f"\n🔄 Starting restore operation...")
        
        if kwargs.get('table'):
            success = restore_mgr.restore_table(
                backup_file=kwargs['backup_file'],
                table_name=kwargs['table'],
                local_file=kwargs.get('local_file', False)
            )
        else:
            success = restore_mgr.restore_full(
                backup_file=kwargs['backup_file'],
                local_file=kwargs.get('local_file', False)
            )
        
        if success:
            click.echo("✅ Restore completed successfully!")
            sys.exit(0)
        else:
            click.echo("❌ Restore failed!", err=True)
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--db-type', type=click.Choice(['mysql', 'postgresql', 'mongodb']), required=True, help='Database type')
@click.option('--host', default='localhost', help='Database host')
@click.option('--port', type=int, help='Database port')
@click.option('--username', '-u', required=True, help='Database username')
@click.option('--password', '-p', required=True, help='Database password')
@click.option('--database', '-d', required=True, help='Database name')
def test_connection(db_type, host, port, username, password, database):
    """
    Test database connection.
    
    Example:
    
      dbbackup test-connection --db-type mysql --host localhost \\
        --port 3306 --username root --password secret --database mydb
    """
    try:
        # Set default ports
        if not port:
            default_ports = {'mysql': 3306, 'postgresql': 5432, 'mongodb': 27017}
            port = default_ports.get(db_type, 3306)
        
        # Create database config
        db_config = DatabaseConfig(
            db_type=db_type,
            host=host,
            port=port,
            username=username,
            password=password,
            database=database
        )
        
        # Import connector factory
        from db_backup_utility.databases.factory import create_connector
        
        click.echo(f"\n🔌 Testing connection to {db_type} database...")
        click.echo(f"   Host: {host}:{port}")
        click.echo(f"   Database: {database}")
        
        # Create and test connector
        connector = create_connector(db_config)
        
        with connector:
            if connector.test_connection():
                click.echo("\n✅ Connection successful!")
                
                # Get database info
                size = connector.get_database_size()
                tables = connector.get_tables()
                
                from db_backup_utility.utils.helpers import format_bytes
                click.echo(f"\n📊 Database Information:")
                click.echo(f"   Size: {format_bytes(size)}")
                click.echo(f"   Tables/Collections: {len(tables)}")
                
                sys.exit(0)
            else:
                click.echo("\n❌ Connection failed!", err=True)
                sys.exit(1)
                
    except Exception as e:
        click.echo(f"\n❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--storage-type', type=click.Choice(['local', 's3', 'gcp', 'azure']), default='local', help='Storage type')
@click.option('--storage-path', required=True, help='Local storage path or cloud bucket/container name')
@click.option('--prefix', help='Filter backups by prefix')
@click.option('--aws-access-key', help='AWS access key (for S3)')
@click.option('--aws-secret-key', help='AWS secret key (for S3)')
@click.option('--s3-region', help='AWS S3 region')
@click.option('--gcp-credentials', help='GCP credentials file path')
@click.option('--gcp-project', help='GCP project ID')
@click.option('--azure-account-name', help='Azure storage account name')
@click.option('--azure-account-key', help='Azure storage account key')
def list_backups(storage_type, storage_path, prefix, **kwargs):
    """
    List available backups in storage.
    
    Example:
    
      dbbackup list-backups --storage-type local --storage-path ./backups
      dbbackup list-backups --storage-type s3 --storage-path my-bucket --prefix mydb_
    """
    try:
        # Create storage config
        storage_config = StorageConfig(
            storage_type=storage_type,
            local_path=storage_path if storage_type == 'local' else None,
            s3_bucket=storage_path if storage_type == 's3' else None,
            s3_region=kwargs.get('s3_region'),
            aws_access_key=kwargs.get('aws_access_key'),
            aws_secret_key=kwargs.get('aws_secret_key'),
            gcp_bucket=storage_path if storage_type == 'gcp' else None,
            gcp_project=kwargs.get('gcp_project'),
            gcp_credentials_file=kwargs.get('gcp_credentials'),
            azure_container=storage_path if storage_type == 'azure' else None,
            azure_account_name=kwargs.get('azure_account_name'),
            azure_account_key=kwargs.get('azure_account_key')
        )
        
        # Create storage handler
        from db_backup_utility.storage.factory import create_storage_handler
        storage_handler = create_storage_handler(storage_config)
        
        # List backups
        backups = storage_handler.list_files(prefix=prefix)
        
        if not backups:
            click.echo("\n📦 No backups found")
            sys.exit(0)
        
        click.echo(f"\n📦 Found {len(backups)} backup(s):\n")
        for backup in sorted(backups):
            click.echo(f"   • {backup}")
        
        sys.exit(0)
        
    except Exception as e:
        click.echo(f"\n❌ Error: {e}", err=True)
        sys.exit(1)


def _build_config_from_args(kwargs):
    """Build configuration from CLI arguments."""
    # Set default ports
    default_ports = {'mysql': 3306, 'postgresql': 5432, 'mongodb': 27017}
    port = kwargs.get('port') or default_ports.get(kwargs['db_type'], 3306)
    
    # Database config
    db_config = DatabaseConfig(
        db_type=kwargs['db_type'],
        host=kwargs.get('host', 'localhost'),
        port=port,
        username=kwargs['username'],
        password=kwargs['password'],
        database=kwargs['database']
    )
    
    # Storage config
    storage_path = kwargs.get('storage_path', './backups')
    storage_type = kwargs.get('storage_type', 'local')
    
    storage_config = StorageConfig(
        storage_type=storage_type,
        local_path=storage_path if storage_type == 'local' else None,
        s3_bucket=storage_path if storage_type == 's3' else None,
        s3_region=kwargs.get('s3_region'),
        aws_access_key=kwargs.get('aws_access_key'),
        aws_secret_key=kwargs.get('aws_secret_key'),
        gcp_bucket=storage_path if storage_type == 'gcp' else None,
        gcp_project=kwargs.get('gcp_project'),
        gcp_credentials_file=kwargs.get('gcp_credentials'),
        azure_container=storage_path if storage_type == 'azure' else None,
        azure_account_name=kwargs.get('azure_account_name'),
        azure_account_key=kwargs.get('azure_account_key')
    )
    
    # Backup config
    backup_config = BackupConfig(
        backup_type=kwargs.get('backup_type', 'full'),
        compress=kwargs.get('compress', True)
    )
    
    # Create config
    config = Config()
    config.database = db_config
    config.storage = storage_config
    config.backup = backup_config
    
    return config


def main():
    """Main entry point for the CLI."""
    cli(obj={})


if __name__ == '__main__':
    main()
