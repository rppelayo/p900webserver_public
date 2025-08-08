# Upgrade Package System

## Overview

The new upgrade package system replaces the old separate upload fields for firmware and webserver files with a single, comprehensive upgrade package approach. This system provides better security, validation, and management of system upgrades.

## Key Features

1. **Single Package Upload**: Upload one compressed archive containing all upgrade files
2. **Automatic Extraction**: The system automatically extracts and validates the package
3. **Manifest Validation**: Optional SHA256 checksum validation for security
4. **Script Execution**: Automatic execution of upgrade scripts within the package
5. **Centralized Management**: View and manage all upgrade packages in one place

## Package Structure

Your upgrade package should be a `.tar.gz` or `.tgz` compressed archive containing:

```
upgrade_package.tar.gz
├── upgrade.sh          # Main upgrade script (required)
├── manifest.txt        # Optional file validation manifest
├── p900master.zip     # Firmware files
├── p900webserver.zip  # Webserver files
└── other_files...     # Any additional files needed
```

## Required Files

### 1. Upgrade Script
The package must contain one of these script files:
- `upgrade.sh` (recommended)
- `install.sh`
- `upgrade.py`
- `install.py`

The script will be executed automatically when the package is uploaded.

### 2. Optional Manifest File
Create a `manifest.txt` file for file validation:

```
filename1.zip a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456
filename2.zip f1e2d3c4b5a6789012345678901234567890abcdef1234567890abcdef123456
upgrade.sh 1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234
```

To generate hashes: `sha256sum filename > manifest.txt`

## Creating an Upgrade Package

1. **Prepare your files**:
   ```bash
   mkdir upgrade_package
   cd upgrade_package
   ```

2. **Add your upgrade files**:
   ```bash
   cp /path/to/p900master.zip .
   cp /path/to/p900webserver.zip .
   cp /path/to/upgrade.sh .
   ```

3. **Create manifest (optional)**:
   ```bash
   sha256sum *.zip upgrade.sh > manifest.txt
   ```

4. **Create the package**:
   ```bash
   tar -czf upgrade_package.tar.gz *
   ```

## Uploading and Processing

1. Go to **Script > Upgrade Packages**
2. Click **"Upload Package"**
3. Enter a package name and select your `.tar.gz` file
4. Click **"Upload Package"**

The system will:
1. Extract the package
2. Validate the manifest (if present)
3. Execute the upgrade script
4. Display the results

## Sample Upgrade Script

See `upgrade_script_template.sh` for a complete example script that:
- Validates required files
- Checks manifest hashes
- Creates backups
- Stops services
- Installs new files
- Runs migrations
- Restarts services
- Verifies installation

## Security Features

- **File Size Limit**: Maximum 100MB per package
- **Hash Validation**: SHA256 checksums for all files
- **Script Execution**: Controlled execution environment
- **Logging**: Complete upgrade logs for audit

## Troubleshooting

### Common Issues

1. **"No upgrade script found"**
   - Ensure your package contains `upgrade.sh`, `install.sh`, `upgrade.py`, or `install.py`

2. **"Manifest validation failed"**
   - Check that all files listed in `manifest.txt` exist in the package
   - Verify that SHA256 hashes match the actual files

3. **"Upgrade failed"**
   - Check the upgrade log for specific error messages
   - Ensure your upgrade script has proper error handling

### Viewing Logs

1. Go to **Script > Upgrade Packages**
2. Find your package in the list
3. Click **"View Log"** to see detailed upgrade output

## Migration from Old System

The old separate upload system is still available but deprecated. To migrate:

1. **Old System**: Separate uploads for firmware and webserver files
2. **New System**: Single upgrade package with all files

Benefits of the new system:
- Better security through manifest validation
- Centralized upgrade management
- Automatic script execution
- Comprehensive logging
- Easier rollback and troubleshooting

## Best Practices

1. **Always include a manifest** for production upgrades
2. **Test packages** in a development environment first
3. **Create backups** before major upgrades
4. **Use descriptive package names** for easy identification
5. **Include rollback procedures** in your upgrade scripts
6. **Monitor upgrade logs** for any issues

## File Locations

- **Upload Storage**: `/tmp/upload/upgrade_packages/`
- **Extraction Directory**: `/tmp/upload/extract_[package_id]/`
- **Backup Directory**: `/tmp/backup_[timestamp]/`

## Support

For issues with the upgrade package system, check:
1. Upgrade package logs in the web interface
2. System logs: `journalctl -u p900webserver`
3. Package extraction logs in `/tmp/upload/` 