# Database-backup-utility

### A CLI tool for automated database backup and restore across MySQL, PostgreSQL, and MongoDB — with local and cloud storage backends.

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-supported-4479A1?style=flat-square&logo=mysql&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-supported-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-supported-47A248?style=flat-square&logo=mongodb&logoColor=white)
![AWS S3](https://img.shields.io/badge/AWS_S3-supported-FF9900?style=flat-square&logo=amazons3&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)


<img width="1244" height="966" alt="diagram-export-6-10-2026-11_35_19-PM" src="https://github.com/user-attachments/assets/cf16db91-6e03-4064-8aa4-f41b9dfc8772" />


## What it does

`dbbackup` wraps the native dump tools (`mysqldump`, `pg_dump`, `mongodump`) with a consistent CLI interface, adds gzip compression, handles upload/download to four storage backends, and provides a restore path that mirrors the backup path exactly. The goal is a single command to back up any database to anywhere, and a single command to bring it back.

---

## Technical decisions worth knowing

**Strategy pattern for database connectors** — `DatabaseConnector` is an abstract base class. Each database type (`MySQLConnector`, `PostgreSQLConnector`, `MongoDBConnector`) implements the same interface: `backup_full`, `backup_table`, `restore_full`, `restore_table`, `get_database_size`, `get_tables`. The `BackupManager` and `RestoreManager` never know which database they're talking to.

**Strategy pattern for storage backends** — same design for storage. `StorageHandler` ABC, four concrete implementations (local, S3, GCS, Azure). The managers call `upload` and `download` — storage routing is handled entirely by the factory.

**Temp directory isolation** — all intermediate files (pre-compression backup, decompressed restore) go into a `tempfile.mkdtemp()` directory that is cleaned up in a `finally` block and `__del__`. A crash mid-backup doesn't leave uncompressed database dumps sitting on disk.

**Password handling** — PostgreSQL credentials are passed via the `PGPASSWORD` environment variable rather than as CLI flags, so they don't appear in process lists. MySQL uses `--password=` (mysqldump's own convention). Neither ends up in logs.

**Config layering** — configuration can come from a JSON file, a YAML file, environment variables, or direct CLI flags. The `Config.from_file()`, `Config.from_env()`, and `Config.from_dict()` classmethods all produce the same `Config` dataclass, which gets validated once before anything runs.

---

## Install

```bash
git clone https://github.com/kisugez/Database-Backup-Utility-Tool.git
cd Database-Backup-Utility-Tool
pip install -r requirements.txt
pip install -e .
```

**Prerequisites** — the relevant native CLI tools must be in your PATH:

| Database | Required tools |
|----------|---------------|
| MySQL | `mysql`, `mysqldump` |
| PostgreSQL | `psql`, `pg_dump`, `pg_restore` |
| MongoDB | `mongodump`, `mongorestore` |

---

## Usage

### Test your connection first

```bash
dbbackup test-connection \
  --db-type postgresql \
  --host localhost --port 5432 \
  --username postgres --password yourpass \
  --database mydb
```

### Backup to local storage

```bash
dbbackup backup \
  --db-type mysql \
  --host localhost --username root --password yourpass \
  --database mydb \
  --storage-path ./backups
```

### Backup to S3

```bash
dbbackup backup \
  --db-type postgresql \
  --host localhost --username postgres --password yourpass \
  --database mydb \
  --storage-type s3 \
  --storage-path my-backup-bucket \
  --aws-access-key KEY --aws-secret-key SECRET --s3-region us-east-1
```

### Restore

```bash
dbbackup restore \
  --db-type postgresql \
  --host localhost --username postgres --password yourpass \
  --database mydb \
  --backup-file mydb_full_20240118_120000.dump.gz \
  --storage-path ./backups
```

### List available backups

```bash
dbbackup list-backups --storage-type local --storage-path ./backups
```

### Using a config file instead of flags

```yaml
# config.yaml
database:
  db_type: postgresql
  host: localhost
  port: 5432
  username: postgres
  password: yourpass
  database: mydb

storage:
  storage_type: s3
  s3_bucket: my-backup-bucket
  s3_region: us-east-1
  aws_access_key: KEY
  aws_secret_key: SECRET

backup:
  backup_type: full
  compress: true
  compression_level: 6
  retention_days: 30
```

```bash
dbbackup --config config.yaml backup
```

---

## Storage backends

| Backend | Config key | Required credentials |
|---------|-----------|---------------------|
| Local filesystem | `local` | `--storage-path` |
| AWS S3 | `s3` | `--aws-access-key`, `--aws-secret-key`, `--s3-region` |
| Google Cloud Storage | `gcp` | `--gcp-credentials`, `--gcp-project` |
| Azure Blob Storage | `azure` | `--azure-account-name`, `--azure-account-key` |

---

## Automation

**Cron (daily at 2 AM):**

```bash
0 2 * * * /usr/local/bin/dbbackup --config /etc/backup/config.yaml backup >> /var/log/db-backup.log 2>&1
```

**Environment variables (no config file needed):**

```bash
export DB_TYPE=postgresql
export DB_HOST=localhost
export DB_USER=postgres
export DB_PASSWORD=yourpass
export DB_NAME=mydb
export STORAGE_TYPE=local
export STORAGE_PATH=./backups
```

---

## Project structure

```
Database-Backup-Utility-Tool/
├── db_backup_utility/
│   ├── cli.py                       # Click CLI — entry point
│   ├── core/
│   │   ├── config.py                # Config dataclasses + loaders (file, env, dict)
│   │   └── logger.py                # Coloured console + optional file logging
│   ├── databases/
│   │   ├── base.py                  # DatabaseConnector ABC
│   │   ├── mysql_connector.py
│   │   ├── postgresql_connector.py
│   │   ├── mongodb_connector.py
│   │   └── factory.py               # create_connector(config) factory
│   ├── storage/
│   │   ├── base.py                  # StorageHandler ABC
│   │   ├── local_storage.py
│   │   ├── s3_storage.py
│   │   ├── gcp_storage.py
│   │   ├── azure_storage.py
│   │   └── factory.py               # create_storage_handler(config) factory
│   ├── backup/manager.py            # BackupManager — orchestrates dump → compress → upload
│   ├── restore/manager.py           # RestoreManager — orchestrates download → decompress → restore
│   └── utils/
│       ├── compression.py           # gzip compress/decompress with chunked I/O
│       └── helpers.py               # filename generation, checksums, byte formatting
├── config.example.json
├── config.example.yaml
├── .env.example
├── requirements.txt
├── setup.py
└── EXAMPLES.md                      # 22 worked examples covering every backup/restore scenario
```

---

## Security notes

Credentials are never written to disk or included in log output. PostgreSQL passwords are passed via environment variable (`PGPASSWORD`) to avoid exposure in process listings. Config files containing credentials should have restricted permissions (`chmod 600`). The `.gitignore` excludes all `*.sql`, `*.dump`, `*.gz`, and config files with passwords by default.

---

## License

MIT — see [LICENSE](LICENSE)
