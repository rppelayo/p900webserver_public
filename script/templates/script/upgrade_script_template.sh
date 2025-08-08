#!/bin/bash
# Sample Upgrade Script Template
# This script will be executed when an upgrade package is uploaded
# Place this file in your upgrade package as upgrade.sh

set -e  # Exit on any error

echo "Starting upgrade process..."

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "Script directory: $SCRIPT_DIR"

# Example: Check if required files exist
if [ ! -f "$SCRIPT_DIR/p900master.zip" ]; then
    echo "ERROR: p900master.zip not found in package"
    exit 1
fi

if [ ! -f "$SCRIPT_DIR/p900webserver.zip" ]; then
    echo "ERROR: p900webserver.zip not found in package"
    exit 1
fi

# Example: Validate file checksums (if manifest.txt exists)
if [ -f "$SCRIPT_DIR/manifest.txt" ]; then
    echo "Validating file checksums..."
    while IFS= read -r line; do
        if [[ $line =~ ^[[:space:]]*$ ]]; then
            continue  # Skip empty lines
        fi
        
        filename=$(echo "$line" | awk '{print $1}')
        expected_hash=$(echo "$line" | awk '{print $2}')
        
        if [ -f "$SCRIPT_DIR/$filename" ]; then
            actual_hash=$(sha256sum "$SCRIPT_DIR/$filename" | awk '{print $1}')
            if [ "$actual_hash" != "$expected_hash" ]; then
                echo "ERROR: Hash mismatch for $filename"
                exit 1
            fi
            echo "✓ $filename validated"
        else
            echo "ERROR: File $filename listed in manifest but not found"
            exit 1
        fi
    done < "$SCRIPT_DIR/manifest.txt"
    echo "All files validated successfully"
fi

# Example: Backup current system
echo "Creating backup..."
backup_dir="/tmp/backup_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$backup_dir"
cp -r /root/p900webserver "$backup_dir/" || echo "Warning: Could not backup webserver"
echo "Backup created at: $backup_dir"

# Example: Stop services before upgrade
echo "Stopping services..."
systemctl stop p900webserver || echo "Warning: Could not stop p900webserver"
systemctl stop p900master || echo "Warning: Could not stop p900master"

# Example: Extract and install new files
echo "Installing new files..."

# Install webserver files
if [ -f "$SCRIPT_DIR/p900webserver.zip" ]; then
    echo "Installing webserver files..."
    unzip -o "$SCRIPT_DIR/p900webserver.zip" -d /tmp/webserver_temp/
    cp -r /tmp/webserver_temp/* /root/p900webserver/
    chmod +x /root/p900webserver/manage.py
    rm -rf /tmp/webserver_temp/
fi

# Install master files
if [ -f "$SCRIPT_DIR/p900master.zip" ]; then
    echo "Installing master files..."
    unzip -o "$SCRIPT_DIR/p900master.zip" -d /tmp/master_temp/
    cp -r /tmp/master_temp/* /usr/local/bin/
    chmod +x /usr/local/bin/p900master
    rm -rf /tmp/master_temp/
fi

# Example: Run database migrations
echo "Running database migrations..."
cd /root/p900webserver
python manage.py migrate --noinput

# Example: Restart services
echo "Restarting services..."
systemctl start p900master || echo "Warning: Could not start p900master"
systemctl start p900webserver || echo "Warning: Could not start p900webserver"

# Example: Verify installation
echo "Verifying installation..."
if systemctl is-active --quiet p900webserver; then
    echo "✓ p900webserver is running"
else
    echo "✗ p900webserver is not running"
    exit 1
fi

if systemctl is-active --quiet p900master; then
    echo "✓ p900master is running"
else
    echo "✗ p900master is not running"
    exit 1
fi

echo "Upgrade completed successfully!"
echo "System will reboot in 10 seconds..."
sleep 10
reboot 