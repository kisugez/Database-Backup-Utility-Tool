# Database Backup Utility - Usage Examples

This document provides practical examples and use cases for the Database Backup Utility.

## Prerequisites

Before running these examples, ensure you have:

1. Installed the package: `pip install -e .`
2. Installed all dependencies: `pip install -r requirements.txt`
3. Database command-line tools installed (mysql, mysqldump, pg_dump, mongodump, etc.)
4. A running database instance to test with

## Basic Usage Examples

### Example 1: Test Database Connection

Before performing any backup, test your database connection:

```bash
# MySQL
dbbackup test-connection \
  --db-type mysql \
  --host localhost \
  --port 3306 \
  --username root \
  --password mypassword \
  --database testdb

# PostgreSQL
dbbackup test-connection \
  --db-type postgresql \
  --host localhost \
  --port 5432 \
  --username postgres \
  --password mypassword \
  --database testdb

# MongoDB
dbbackup test-connection \
  --db-type mongodb \
  --host localhost \
  --port 27017 \
  --username admin \
  --password mypassword \
  --database testdb
```

### Example 2: Simple Local Backup

```bash
# Create a backup directory
mkdir -p ./backups

# Backup MySQL database
dbbackup backup \
  --db-type mysql \
  --host localhost \
  --port 3306 \
  --username root \
  --password mypassword \
  --database testdb \
  --storage-path ./backups

# List created backups
dbbackup list-backups \
  --storage-type local \
  --storage-path ./backups
```

### Example 3: Backup with Compression Disabled

```bash
dbbackup backup \
  --db-type mysql \
  --host localhost \
  --username root \
  --password mypassword \
  --database testdb \
  --storage-path ./backups \
  --no-compress
```

### Example 4: Backup Specific Table

```bash
# MySQL - backup single table
dbbackup backup \
  --db-type mysql \
  --host localhost \
  --username root \
  --password mypassword \
  --database testdb \
  --table users \
  --storage-path ./backups

# MongoDB - backup single collection
dbbackup backup \
  --db-type mongodb \
  --host localhost \
  --username admin \
  --password mypassword \
  --database testdb \
  --table users \
  --storage-path ./backups
```

### Example 5: Restore from Backup

```bash
# Full database restore
dbbackup restore \
  --db-type mysql \
  --host localhost \
  --username root \
  --password mypassword \
  --database testdb \
  --backup-file testdb_full_20240118_120000.sql.gz \
  --storage-path ./backups

# Restore specific table
dbbackup restore \
  --db-type mysql \
  --host localhost \
  --username root \
  --password mypassword \
  --database testdb \
  --backup-file users_full_20240118_120000.sql.gz \
  --storage-path ./backups \
  --table users
```

### Example 6: Restore from Local File

```bash
dbbackup restore \
  --db-type postgresql \
  --host localhost \
  --username postgres \
  --password mypassword \
  --database testdb \
  --backup-file /path/to/specific/backup.dump.gz \
  --local-file
```

## Using Configuration Files

### Example 7: Backup Using JSON Config

Create `myconfig.json`:
```json
{
  "database": {
    "db_type": "mysql",
    "host": "localhost",
    "port": 3306,
    "username": "root",
    "password": "mypassword",
    "database": "testdb"
  },
  "storage": {
    "storage_type": "local",
    "local_path": "./backups"
  },
  "backup": {
    "backup_type": "full",
    "compress": true,
    "compression_level": 9
  },
  "log_file": "backup.log"
}
```

Run backup:
```bash
dbbackup --config myconfig.json backup
```

### Example 8: Backup Using YAML Config

Create `myconfig.yaml`:
```yaml
database:
  db_type: postgresql
  host: localhost
  port: 5432
  username: postgres
  password: mypassword
  database: testdb

storage:
  storage_type: local
  local_path: ./backups

backup:
  backup_type: full
  compress: true
  compression_level: 6

log_file: backup.log
```

Run backup:
```bash
dbbackup --config myconfig.yaml backup
```

## Cloud Storage Examples

### Example 9: AWS S3 Backup

```bash
dbbackup backup \
  --db-type mysql \
  --host localhost \
  --username root \
  --password mypassword \
  --database testdb \
  --storage-type s3 \
  --storage-path my-backup-bucket \
  --aws-access-key AKIAIOSFODNN7EXAMPLE \
  --aws-secret-key wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY \
  --s3-region us-east-1
```

List S3 backups:
```bash
dbbackup list-backups \
  --storage-type s3 \
  --storage-path my-backup-bucket \
  --aws-access-key AKIAIOSFODNN7EXAMPLE \
  --aws-secret-key wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
```

Restore from S3:
```bash
dbbackup restore \
  --db-type mysql \
  --host localhost \
  --username root \
  --password mypassword \
  --database testdb \
  --backup-file testdb_full_20240118_120000.sql.gz \
  --storage-type s3 \
  --storage-path my-backup-bucket \
  --aws-access-key AKIAIOSFODNN7EXAMPLE \
  --aws-secret-key wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
```

### Example 10: Google Cloud Storage Backup

```bash
dbbackup backup \
  --db-type postgresql \
  --host localhost \
  --username postgres \
  --password mypassword \
  --database testdb \
  --storage-type gcp \
  --storage-path my-backup-bucket \
  --gcp-project my-project-id \
  --gcp-credentials /path/to/service-account-key.json
```

### Example 11: Azure Blob Storage Backup

```bash
dbbackup backup \
  --db-type mongodb \
  --host localhost \
  --username admin \
  --password mypassword \
  --database testdb \
  --storage-type azure \
  --storage-path my-backup-container \
  --azure-account-name mystorageaccount \
  --azure-account-key "your-account-key-here"
```

## Advanced Usage

### Example 12: Backup with Debug Logging

```bash
dbbackup --log-level DEBUG --log-file debug.log backup \
  --db-type mysql \
  --host localhost \
  --username root \
  --password mypassword \
  --database testdb \
  --storage-path ./backups
```

### Example 13: Filter Backups by Prefix

```bash
# List only backups starting with "testdb_"
dbbackup list-backups \
  --storage-type local \
  --storage-path ./backups \
  --prefix testdb_
```

### Example 14: Environment Variables

```bash
# Set environment variables
export DB_TYPE=mysql
export DB_HOST=localhost
export DB_PORT=3306
export DB_USER=root
export DB_PASSWORD=mypassword
export DB_NAME=testdb
export STORAGE_TYPE=local
export STORAGE_PATH=./backups

# You can still use the CLI (though config from env requires code modification)
# For now, use config file or CLI arguments
```

## Automation Examples

### Example 15: Cron Job for Daily Backups

Add to crontab (`crontab -e`):

```bash
# Daily backup at 2 AM
0 2 * * * /usr/local/bin/dbbackup --config /path/to/config.json backup >> /var/log/db-backup.log 2>&1
```

### Example 16: Bash Script for Multiple Databases

Create `backup-all.sh`:

```bash
#!/bin/bash

DATABASES=("db1" "db2" "db3")

for db in "${DATABASES[@]}"; do
  echo "Backing up $db..."
  dbbackup backup \
    --db-type mysql \
    --host localhost \
    --username root \
    --password mypassword \
    --database "$db" \
    --storage-path ./backups
done

echo "All backups completed!"
```

Make it executable and run:
```bash
chmod +x backup-all.sh
./backup-all.sh
```

### Example 17: Python Script for Scheduled Backups

Create `scheduled_backup.py`:

```python
#!/usr/bin/env python3
import schedule
import time
import subprocess
import logging

logging.basicConfig(level=logging.INFO)

def backup_database():
    logging.info("Starting scheduled backup...")
    result = subprocess.run([
        'dbbackup', 'backup',
        '--db-type', 'mysql',
        '--host', 'localhost',
        '--username', 'root',
        '--password', 'mypassword',
        '--database', 'testdb',
        '--storage-path', './backups'
    ])
    
    if result.returncode == 0:
        logging.info("Backup completed successfully!")
    else:
        logging.error("Backup failed!")

# Schedule backup every day at 2 AM
schedule.every().day.at("02:00").do(backup_database)

# Or schedule every hour
# schedule.every().hour.do(backup_database)

logging.info("Backup scheduler started...")
while True:
    schedule.run_pending()
    time.sleep(60)
```

Run:
```bash
python scheduled_backup.py
```

## Testing the Installation

### Quick Test

```bash
# 1. Check if command is available
dbbackup --help

# 2. Verify version
python -c "import db_backup_utility; print(db_backup_utility.__version__)"

# 3. Test imports
python -c "from db_backup_utility.cli import main; print('CLI import successful')"

# 4. Test with dummy config
echo '{"database":{"db_type":"mysql","host":"localhost","port":3306,"username":"test","password":"test","database":"test"},"storage":{"storage_type":"local","local_path":"./backups"},"backup":{"backup_type":"full","compress":true}}' > test-config.json

dbbackup --config test-config.json list-backups --storage-path ./backups 2>&1 || echo "Expected to fail without database"
rm test-config.json
```

## Troubleshooting Examples

### Example 18: Connection Timeout

If connection times out, check:

```bash
# Test network connectivity
ping database-host

# Check if port is open
telnet database-host 3306

# Verify database is running
# For MySQL
systemctl status mysql

# For PostgreSQL
systemctl status postgresql
```

### Example 19: Permission Denied

If you get permission errors:

```bash
# Check database user permissions
# MySQL
mysql -u root -p -e "SHOW GRANTS FOR 'username'@'localhost';"

# PostgreSQL
psql -U postgres -c "\\du username"
```

### Example 20: Large Database Backup

For very large databases, use:

```bash
# Increase timeout (if implemented in future)
# Use compression for space savings
# Monitor disk space
df -h

# Run backup with verbose logging
dbbackup --log-level DEBUG backup \
  --db-type mysql \
  --host localhost \
  --username root \
  --password mypassword \
  --database large_database \
  --storage-path ./backups \
  --compress
```

## Security Best Practices

### Example 21: Using Environment Variables for Passwords

Instead of passing passwords on command line:

```bash
# Create .env file (make sure it's in .gitignore)
echo "DB_PASSWORD=mypassword" > .env.local

# Use in script
export $(cat .env.local | xargs)
dbbackup backup \
  --db-type mysql \
  --host localhost \
  --username root \
  --password "$DB_PASSWORD" \
  --database testdb \
  --storage-path ./backups

# Clean up
unset DB_PASSWORD
```

### Example 22: Secure Config File Permissions

```bash
# Create config file
cat > secure-config.json << EOF
{
  "database": {
    "db_type": "mysql",
    "host": "localhost",
    "port": 3306,
    "username": "root",
    "password": "mypassword",
    "database": "testdb"
  }
}
EOF

# Restrict permissions
chmod 600 secure-config.json

# Use it
dbbackup --config secure-config.json backup --storage-path ./backups
```

## Notes

- Always test backups by performing a restore to ensure they work
- Monitor backup sizes and adjust retention policies accordingly
- Store backups in multiple locations for redundancy
- Regularly test your restore procedures
- Keep your database tools and this utility up to date
- Never commit configuration files with passwords to version control
