# Enhanced Manifest System

## Overview

The enhanced manifest system allows you to specify where each file should be installed during the upgrade process. This provides automatic file placement based on the manifest, making upgrades more reliable and consistent.

## Manifest Format

The enhanced manifest uses this format:
```
filename sha256_hash destination_path
```

### Example Manifest
```
# Enhanced Manifest File
# Format: filename sha256_hash destination_path

p900master.zip a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456 /usr/local/bin/
p900webserver.zip f1e2d3c4b5a6789012345678901234567890abcdef1234567890abcdef123456 /root/p900webserver/
config.json 1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234 /etc/p900/
upgrade.sh 1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234 SCRIPT
```

## Destination Paths

### Absolute Paths
- `/usr/local/bin/` - System binaries
- `/root/p900webserver/` - Web server files
- `/etc/p900/` - Configuration files
- `/var/log/p900/` - Log files

### Special Keywords
- `SYSTEM` - Maps to `/usr/local/bin/`
- `WEBSERVER` - Maps to `/root/p900webserver/`
- `MASTER` - Maps to `/usr/local/bin/`
- `CONFIG` - Maps to `/etc/p900/`
- `BACKUP` - Maps to `/root/p900backups/`
- `LOGS` - Maps to `/var/log/p900/`
- `SCRIPT` - Script file (not installed, just validated)

### Automatic Detection
If no destination is specified, the system automatically determines the destination based on:
- **Filename patterns**: Files containing "p900master" go to `/usr/local/bin/`
- **File extensions**: `.zip` files go to `/tmp/extracted/`
- **Default**: Other files go to `/tmp/installed/`

## Creating Enhanced Manifests

### Method 1: Manual Creation
Create a `manifest.txt` file with the format shown above.

### Method 2: Using the Generator Script
```bash
# Generate manifest for current directory
python3 generate_manifest.py /path/to/upgrade/files/

# Generate with custom output file
python3 generate_manifest.py /path/to/upgrade/files/ -o my_manifest.txt

# Generate with custom destinations
python3 generate_manifest.py /path/to/upgrade/files/ -d destinations.json
```

### Custom Destinations File (JSON)
```json
{
    "myfile.zip": "/custom/path/",
    "config.json": "/etc/myapp/",
    "script.sh": "/usr/local/bin/"
}
```

## Enhanced Upgrade Script

The enhanced upgrade script (`enhanced_upgrade_script.sh`) can:

1. **Parse the manifest** and extract destination paths
2. **Validate file hashes** to ensure integrity
3. **Install files automatically** to their specified destinations
4. **Handle different file types** (zip files are extracted, others are copied)
5. **Fall back to manual installation** if no manifest is found

### Features
- **Automatic directory creation** for destination paths
- **File type detection** for proper handling (zip extraction vs file copy)
- **Permission setting** for executable files
- **Error handling** with detailed logging
- **Backward compatibility** with old-style manifests

## Usage Examples

### Basic Package
```
upgrade_package.tar.gz
├── upgrade.sh
├── manifest.txt
├── p900master.zip
└── p900webserver.zip
```

### Advanced Package
```
upgrade_package.tar.gz
├── enhanced_upgrade_script.sh
├── manifest.txt
├── p900master.zip
├── p900webserver.zip
├── config.json
├── backup_data.zip
└── custom_script.py
```

### Sample Manifest for Advanced Package
```
# Enhanced Manifest File
# Format: filename sha256_hash destination_path

enhanced_upgrade_script.sh 1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234 SCRIPT
p900master.zip a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456 /usr/local/bin/
p900webserver.zip f1e2d3c4b5a6789012345678901234567890abcdef1234567890abcdef123456 /root/p900webserver/
config.json 1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234 /etc/p900/
backup_data.zip 4567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef123456 /root/p900backups/
custom_script.py 7890abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890 /usr/local/bin/
```

## Benefits

1. **Automatic Installation**: Files are installed to correct locations automatically
2. **Consistency**: Same files always go to same locations
3. **Flexibility**: Can specify custom destinations for any file
4. **Security**: Hash validation ensures file integrity
5. **Reliability**: Fallback to manual installation if manifest is missing
6. **Maintainability**: Easy to understand and modify installation paths

## Migration from Old System

### Old System
- Manual file placement in upgrade script
- No automatic destination detection
- Hard-coded paths in scripts

### New System
- Automatic file placement based on manifest
- Flexible destination specification
- Hash validation for security
- Fallback compatibility

## Best Practices

1. **Always include a manifest** for production upgrades
2. **Use descriptive filenames** that indicate their purpose
3. **Test manifest generation** before creating packages
4. **Use absolute paths** for critical system files
5. **Include hash validation** for all files
6. **Document custom destinations** in package documentation 