# Local Development and Testing Guide

This guide will help you set up the Database Backup Utility for local development and testing.

## Prerequisites

### System Requirements
- **Python**: 3.8 or higher
- **Operating System**: Windows, Linux, or macOS
- **Disk Space**: At least 500MB for dependencies and test databases
- **RAM**: Minimum 2GB recommended

### Database Tools (for testing)

Install the database command-line tools you plan to test:

#### MySQL Tools
```bash
# Ubuntu/Debian
sudo apt-get install mysql-client mysql-server

# macOS
brew install mysql

# Windows
# Download from https://dev.mysql.com/downloads/mysql/
```

#### PostgreSQL Tools
```bash
# Ubuntu/Debian
sudo apt-get install postgresql postgresql-client

# macOS
brew install postgresql

# Windows
# Download from https://www.postgresql.org/download/windows/
```

#### MongoDB Tools
```bash
# Ubuntu/Debian
sudo apt-get install mongodb-database-tools

# macOS
brew install mongodb-database-tools

# Windows
# Download from https://www.mongodb.com/try/download/database-tools
```

## Setting Up Development Environment

### 1. Clone the Repository

```bash
git clone https://github.com/kisugez/Database-Backup-Utility.git
cd Database-Backup-Utility
```

### 2. Create Virtual Environment

It's recommended to use a virtual environment to isolate dependencies:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
# Install all dependencies
pip install -r requirements.txt

# Install the package in development mode
pip install -e .
```

### 4. Verify Installation

```bash
# Check if the command is available
dbbackup --help

# Verify package import
python -c "import db_backup_utility; print('Success! Version:', db_backup_utility.__version__)"
```

## Setting Up Test Databases

### MySQL Test Database

```bash
# Start MySQL service
sudo systemctl start mysql  # Linux
brew services start mysql    # macOS

# Create test database
mysql -u root -p << EOF
CREATE DATABASE test_backup_db;
CREATE USER 'test_user'@'localhost' IDENTIFIED BY 'test_password';
GRANT ALL PRIVILEGES ON test_backup_db.* TO 'test_user'@'localhost';
FLUSH PRIVILEGES;
USE test_backup_db;
CREATE TABLE test_table (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO test_table (name) VALUES ('Test Record 1'), ('Test Record 2');
EOF
```

### PostgreSQL Test Database

```bash
# Start PostgreSQL service
sudo systemctl start postgresql  # Linux
brew services start postgresql    # macOS

# Create test database (as postgres user)
sudo -u postgres psql << EOF
CREATE DATABASE test_backup_db;
CREATE USER test_user WITH PASSWORD 'test_password';
GRANT ALL PRIVILEGES ON DATABASE test_backup_db TO test_user;
\c test_backup_db
CREATE TABLE test_table (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO test_table (name) VALUES ('Test Record 1'), ('Test Record 2');
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO test_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO test_user;
EOF
```

### MongoDB Test Database

```bash
# Start MongoDB service
sudo systemctl start mongod  # Linux
brew services start mongodb-community  # macOS

# Create test database
mongosh << EOF
use test_backup_db
db.createUser({
  user: "test_user",
  pwd: "test_password",
  roles: [{ role: "readWrite", db: "test_backup_db" }]
})
db.test_collection.insertMany([
  { name: "Test Record 1", created_at: new Date() },
  { name: "Test Record 2", created_at: new Date() }
])
EOF
```

## Running Local Tests

### Test 1: Connection Testing

```bash
# Test MySQL connection
dbbackup test-connection \
  --db-type mysql \
  --host localhost \
  --port 3306 \
  --username test_user \
  --password test_password \
  --database test_backup_db

# Test PostgreSQL connection
dbbackup test-connection \
  --db-type postgresql \
  --host localhost \
  --port 5432 \
  --username test_user \
  --password test_password \
  --database test_backup_db

# Test MongoDB connection
dbbackup test-connection \
  --db-type mongodb \
  --host localhost \
  --port 27017 \
  --username test_user \
  --password test_password \
  --database test_backup_db
```

### Test 2: Local Backup

```bash
# Create backup directory
mkdir -p test_backups

# Test MySQL backup
dbbackup backup \
  --db-type mysql \
  --host localhost \
  --username test_user \
  --password test_password \
  --database test_backup_db \
  --storage-path test_backups

# List backups
dbbackup list-backups \
  --storage-type local \
  --storage-path test_backups
```

### Test 3: Restore Testing

```bash
# Get the backup filename from the list command above
BACKUP_FILE=$(ls test_backups/*.sql.gz | head -1 | xargs basename)

# Drop and recreate test table
mysql -u test_user -ptest_password test_backup_db -e "DROP TABLE test_table;"

# Restore from backup
dbbackup restore \
  --db-type mysql \
  --host localhost \
  --username test_user \
  --password test_password \
  --database test_backup_db \
  --backup-file "$BACKUP_FILE" \
  --storage-path test_backups

# Verify restore
mysql -u test_user -ptest_password test_backup_db -e "SELECT * FROM test_table;"
```

### Test 4: Compression Testing

```bash
# Test without compression
dbbackup backup \
  --db-type mysql \
  --host localhost \
  --username test_user \
  --password test_password \
  --database test_backup_db \
  --storage-path test_backups \
  --no-compress

# Compare file sizes
ls -lh test_backups/
```

### Test 5: Configuration File Testing

Create a test config file:

```bash
cat > test_config.json << 'EOF'
{
  "database": {
    "db_type": "mysql",
    "host": "localhost",
    "port": 3306,
    "username": "test_user",
    "password": "test_password",
    "database": "test_backup_db"
  },
  "storage": {
    "storage_type": "local",
    "local_path": "test_backups"
  },
  "backup": {
    "backup_type": "full",
    "compress": true,
    "compression_level": 9
  },
  "log_file": "test_backup.log"
}
EOF

# Run backup with config file
dbbackup --config test_config.json backup
```

## Testing Cloud Storage (Optional)

### AWS S3 Testing

If you have AWS credentials:

```bash
# Set up AWS credentials
export AWS_ACCESS_KEY_ID="your_access_key"
export AWS_SECRET_ACCESS_KEY="your_secret_key"

# Create test bucket (if needed)
aws s3 mb s3://my-test-backup-bucket

# Test S3 backup
dbbackup backup \
  --db-type mysql \
  --host localhost \
  --username test_user \
  --password test_password \
  --database test_backup_db \
  --storage-type s3 \
  --storage-path my-test-backup-bucket \
  --aws-access-key "$AWS_ACCESS_KEY_ID" \
  --aws-secret-key "$AWS_SECRET_ACCESS_KEY" \
  --s3-region us-east-1

# List S3 backups
dbbackup list-backups \
  --storage-type s3 \
  --storage-path my-test-backup-bucket \
  --aws-access-key "$AWS_ACCESS_KEY_ID" \
  --aws-secret-key "$AWS_SECRET_ACCESS_KEY"
```

## Debugging and Troubleshooting

### Enable Debug Logging

```bash
dbbackup --log-level DEBUG --log-file debug.log backup \
  --db-type mysql \
  --host localhost \
  --username test_user \
  --password test_password \
  --database test_backup_db \
  --storage-path test_backups

# View debug logs
tail -f debug.log
```

### Common Issues

#### Issue 1: Command Not Found

```bash
# Reinstall the package
pip uninstall db-backup-utility
pip install -e .

# Verify PATH
which dbbackup
```

#### Issue 2: Database Connection Fails

```bash
# Check if database is running
# MySQL
sudo systemctl status mysql

# PostgreSQL
sudo systemctl status postgresql

# MongoDB
sudo systemctl status mongod

# Test direct connection
mysql -u test_user -ptest_password -h localhost test_backup_db
```

#### Issue 3: Permission Errors

```bash
# Ensure backup directory is writable
chmod 755 test_backups

# Check database user permissions
mysql -u root -p -e "SHOW GRANTS FOR 'test_user'@'localhost';"
```

## Code Quality Checks

### Running Linters (if configured)

```bash
# Install development dependencies
pip install flake8 black mypy pylint

# Run flake8
flake8 db_backup_utility/

# Format code with black
black db_backup_utility/

# Type checking with mypy
mypy db_backup_utility/

# Comprehensive linting with pylint
pylint db_backup_utility/
```

### Manual Code Review

```bash
# Check for common issues
grep -r "TODO" db_backup_utility/
grep -r "FIXME" db_backup_utility/
grep -r "print(" db_backup_utility/  # Should use logger instead
```

## Performance Testing

### Test Large Database Backup

```bash
# Create larger test dataset
mysql -u test_user -ptest_password test_backup_db << EOF
CREATE TABLE large_table (
    id INT AUTO_INCREMENT PRIMARY KEY,
    data TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO large_table (data) 
SELECT REPEAT('x', 1000) FROM 
    (SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4) t1,
    (SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4) t2,
    (SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4) t3,
    (SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4) t4;
EOF

# Time the backup
time dbbackup backup \
  --db-type mysql \
  --host localhost \
  --username test_user \
  --password test_password \
  --database test_backup_db \
  --storage-path test_backups
```

## Cleanup

After testing, clean up test resources:

```bash
# Remove test databases
mysql -u root -p << EOF
DROP DATABASE IF EXISTS test_backup_db;
DROP USER IF EXISTS 'test_user'@'localhost';
EOF

sudo -u postgres psql << EOF
DROP DATABASE IF EXISTS test_backup_db;
DROP USER IF EXISTS test_user;
EOF

mongosh << EOF
use test_backup_db
db.dropUser("test_user")
db.dropDatabase()
EOF

# Remove test backups
rm -rf test_backups/
rm -f test_config.json
rm -f test_backup.log
rm -f debug.log

# Deactivate virtual environment
deactivate
```

## Next Steps

- Read the [Publishing Guide](PUBLISHING_GUIDE.md) to learn how to create releases
- Check [Enterprise Guide](ENTERPRISE_GUIDE.md) for production deployment
- Review [EXAMPLES.md](EXAMPLES.md) for more usage examples

## Getting Help

- Check the [README.md](README.md) for general documentation
- Review logs with `--log-level DEBUG`
- Open an issue on GitHub: https://github.com/kisugez/Database-Backup-Utility/issues
