# Publishing and Release Guide

This guide explains how to test, package, and publish the Database Backup Utility as a GitHub release, making it downloadable and usable by others.

## Table of Contents

1. [Pre-Release Testing](#pre-release-testing)
2. [Version Management](#version-management)
3. [Building Distribution Packages](#building-distribution-packages)
4. [Creating GitHub Releases](#creating-github-releases)
5. [Publishing to PyPI](#publishing-to-pypi)
6. [Distribution Methods](#distribution-methods)
7. [Release Checklist](#release-checklist)

## Pre-Release Testing

Before creating a release, thoroughly test the package:

### 1. Clean Installation Test

```bash
# Create a clean virtual environment
python -m venv test_env
source test_env/bin/activate  # On Windows: test_env\Scripts\activate

# Install from source
pip install .

# Test the installation
dbbackup --help
dbbackup test-connection --db-type mysql --host localhost -u root -p password -d testdb

# Clean up
deactivate
rm -rf test_env
```

### 2. Run Full Test Suite

```bash
# If you add tests in the future
python -m pytest tests/ -v

# Or manually test all commands
./test-suite.sh  # Create this script based on DEVELOPMENT_GUIDE.md tests
```

### 3. Cross-Platform Testing

Test on different operating systems:
- **Linux** (Ubuntu, CentOS, Debian)
- **macOS** (latest version)
- **Windows** (Windows 10/11)

### 4. Database Compatibility Testing

Test with different database versions:
- MySQL 5.7, 8.0
- PostgreSQL 12, 13, 14, 15
- MongoDB 4.4, 5.0, 6.0

## Version Management

### Semantic Versioning

Follow [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`

- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes

### Update Version Number

Edit version in multiple locations:

1. **setup.py**:
```python
setup(
    name="db-backup-utility",
    version="1.0.1",  # Update this
    ...
)
```

2. **db_backup_utility/__init__.py**:
```python
__version__ = "1.0.1"  # Update this
```

3. **Create VERSION file** (optional):
```bash
echo "1.0.1" > VERSION
```

### Commit Version Change

```bash
git add setup.py db_backup_utility/__init__.py
git commit -m "Bump version to 1.0.1"
git push origin copilot/create-cli-database-tool
```

## Building Distribution Packages

### 1. Install Build Tools

```bash
pip install --upgrade build twine wheel setuptools
```

### 2. Clean Previous Builds

```bash
# Remove old build artifacts
rm -rf build/ dist/ *.egg-info/
```

### 3. Build Distribution Packages

```bash
# Build source distribution and wheel
python -m build

# This creates:
# - dist/db-backup-utility-1.0.0.tar.gz (source distribution)
# - dist/db_backup_utility-1.0.0-py3-none-any.whl (wheel)
```

### 4. Verify Built Packages

```bash
# Check package contents
tar -tzf dist/db-backup-utility-1.0.0.tar.gz | head -20

# Test wheel installation
pip install dist/db_backup_utility-1.0.0-py3-none-any.whl
```

### 5. Validate Package with Twine

```bash
# Check for common issues
twine check dist/*
```

## Creating GitHub Releases

### Method 1: Using GitHub Web Interface

1. **Navigate to Repository**
   - Go to https://github.com/kisugez/Database-Backup-Utility

2. **Create Release**
   - Click "Releases" (right sidebar)
   - Click "Draft a new release"

3. **Fill Release Information**
   - **Tag version**: `v1.0.0` (must start with 'v')
   - **Target**: Select your branch (e.g., `copilot/create-cli-database-tool` or `main`)
   - **Release title**: `Database Backup Utility v1.0.0`
   - **Description**: 
   ```markdown
   ## What's New in v1.0.0
   
   ### Features
   - Full database backup and restore for MySQL, PostgreSQL, MongoDB
   - Multiple storage backends (Local, AWS S3, GCP Storage, Azure Blob)
   - Automatic compression with configurable levels
   - Selective table/collection backup and restore
   - Cross-platform support (Windows, Linux, macOS)
   
   ### Installation
   
   **Using pip:**
   ```bash
   pip install db-backup-utility
   ```
   
   **From source:**
   ```bash
   pip install https://github.com/kisugez/Database-Backup-Utility/archive/v1.0.0.tar.gz
   ```
   
   **Download binaries:** See assets below
   
   ### Quick Start
   ```bash
   # Test connection
   dbbackup test-connection --db-type mysql --host localhost -u root -p secret -d mydb
   
   # Backup database
   dbbackup backup --db-type mysql --host localhost -u root -p secret -d mydb --storage-path ./backups
   ```
   
   ### Documentation
   - [README](https://github.com/kisugez/Database-Backup-Utility/blob/v1.0.0/README.md)
   - [Examples](https://github.com/kisugez/Database-Backup-Utility/blob/v1.0.0/EXAMPLES.md)
   - [Enterprise Guide](https://github.com/kisugez/Database-Backup-Utility/blob/v1.0.0/ENTERPRISE_GUIDE.md)
   
   ### System Requirements
   - Python 3.8+
   - Database CLI tools (mysqldump, pg_dump, mongodump)
   
   ### Known Issues
   - None
   
   ### Contributors
   @kisugez
   ```

4. **Attach Assets**
   - Upload distribution files:
     - `db-backup-utility-1.0.0.tar.gz`
     - `db_backup_utility-1.0.0-py3-none-any.whl`
   - Optionally create standalone executables (see below)

5. **Publish Release**
   - Check "Set as the latest release" if this is the newest version
   - Click "Publish release"

### Method 2: Using GitHub CLI

```bash
# Install GitHub CLI
# Linux: sudo apt install gh
# macOS: brew install gh
# Windows: winget install GitHub.cli

# Login to GitHub
gh auth login

# Create release with files
gh release create v1.0.0 \
  dist/db-backup-utility-1.0.0.tar.gz \
  dist/db_backup_utility-1.0.0-py3-none-any.whl \
  --title "Database Backup Utility v1.0.0" \
  --notes-file RELEASE_NOTES.md
```

### Method 3: Using Git Tags and Automation

```bash
# Create and push tag
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0

# Use GitHub Actions to auto-create release (requires workflow)
```

## Publishing to PyPI

Make your package installable via `pip install db-backup-utility`:

### 1. Create PyPI Account

- Register at https://pypi.org/account/register/
- Verify email
- Enable 2FA (recommended)

### 2. Create API Token

- Go to Account Settings → API tokens
- Create token with scope for this project
- Save token securely

### 3. Configure Credentials

```bash
# Create ~/.pypirc file
cat > ~/.pypirc << EOF
[distutils]
index-servers =
    pypi
    testpypi

[pypi]
username = __token__
password = pypi-your-api-token-here

[testpypi]
username = __token__
password = pypi-your-testpypi-token-here
EOF

chmod 600 ~/.pypirc
```

### 4. Test on TestPyPI First

```bash
# Upload to TestPyPI
twine upload --repository testpypi dist/*

# Test installation from TestPyPI
pip install --index-url https://test.pypi.org/simple/ db-backup-utility

# Test the package
dbbackup --help
```

### 5. Upload to PyPI

```bash
# Upload to production PyPI
twine upload dist/*

# Verify on PyPI
# Visit https://pypi.org/project/db-backup-utility/

# Test installation
pip install db-backup-utility
```

## Distribution Methods

### Method 1: pip Install (Recommended)

After publishing to PyPI:

```bash
pip install db-backup-utility
```

### Method 2: Direct from GitHub

```bash
# Install from specific release
pip install https://github.com/kisugez/Database-Backup-Utility/archive/v1.0.0.tar.gz

# Install from main branch (latest)
pip install git+https://github.com/kisugez/Database-Backup-Utility.git

# Install from specific branch
pip install git+https://github.com/kisugez/Database-Backup-Utility.git@copilot/create-cli-database-tool
```

### Method 3: Download and Install

Users can download release files:

```bash
# Download tar.gz
wget https://github.com/kisugez/Database-Backup-Utility/releases/download/v1.0.0/db-backup-utility-1.0.0.tar.gz

# Extract
tar -xzf db-backup-utility-1.0.0.tar.gz
cd db-backup-utility-1.0.0

# Install
pip install .
```

### Method 4: Standalone Executable (Advanced)

Create platform-specific executables using PyInstaller:

```bash
# Install PyInstaller
pip install pyinstaller

# Create executable
pyinstaller --onefile --name dbbackup db_backup_utility/cli.py

# Executable will be in dist/dbbackup
# Package for each platform:
# - Windows: dbbackup.exe
# - Linux: dbbackup
# - macOS: dbbackup

# Upload to GitHub release
```

## Release Checklist

Use this checklist before publishing:

### Pre-Release
- [ ] All tests pass
- [ ] Documentation is up to date
- [ ] CHANGELOG.md updated with release notes
- [ ] Version number incremented in all files
- [ ] No sensitive data in code or config files
- [ ] Dependencies in requirements.txt are current
- [ ] Code passes linting (flake8, pylint)
- [ ] Examples in EXAMPLES.md are tested

### Building
- [ ] Clean build environment (`rm -rf build/ dist/`)
- [ ] Build distribution packages (`python -m build`)
- [ ] Validate packages (`twine check dist/*`)
- [ ] Test installation in clean environment

### Testing
- [ ] Test on Linux
- [ ] Test on macOS  
- [ ] Test on Windows
- [ ] Test MySQL backup/restore
- [ ] Test PostgreSQL backup/restore
- [ ] Test MongoDB backup/restore
- [ ] Test local storage
- [ ] Test cloud storage (S3, GCP, Azure)

### Release
- [ ] Create git tag
- [ ] Push tag to GitHub
- [ ] Create GitHub release
- [ ] Upload distribution files to release
- [ ] Upload to TestPyPI (optional)
- [ ] Upload to PyPI
- [ ] Verify PyPI page looks correct
- [ ] Test `pip install db-backup-utility`

### Post-Release
- [ ] Announce release (Twitter, LinkedIn, etc.)
- [ ] Update documentation links
- [ ] Close related GitHub issues
- [ ] Update project roadmap
- [ ] Monitor for bug reports

## Automated Release Workflow

Create `.github/workflows/release.yml` for automated releases:

```yaml
name: Release

on:
  push:
    tags:
      - 'v*'

jobs:
  build-and-release:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install build twine
    
    - name: Build package
      run: python -m build
    
    - name: Create GitHub Release
      uses: softprops/action-gh-release@v1
      with:
        files: dist/*
        generate_release_notes: true
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
    
    - name: Publish to PyPI
      env:
        TWINE_USERNAME: __token__
        TWINE_PASSWORD: ${{ secrets.PYPI_API_TOKEN }}
      run: twine upload dist/*
```

## Version History Tracking

Maintain a CHANGELOG.md:

```markdown
# Changelog

All notable changes to this project will be documented in this file.

## [1.0.1] - 2024-01-20

### Fixed
- Bug fix for MongoDB connection timeout

### Changed
- Improved error messages

## [1.0.0] - 2024-01-18

### Added
- Initial release
- MySQL, PostgreSQL, MongoDB support
- Multiple storage backends
- Compression support
```

## Support and Maintenance

After release:

1. **Monitor Issues**: Respond to bug reports and feature requests
2. **Security Updates**: Apply security patches promptly
3. **Dependency Updates**: Keep dependencies current
4. **Documentation**: Update docs based on user feedback
5. **Community**: Engage with users and contributors

## Getting Help

- GitHub Issues: https://github.com/kisugez/Database-Backup-Utility/issues
- PyPI Package: https://pypi.org/project/db-backup-utility/
- Documentation: See README.md and other guides
