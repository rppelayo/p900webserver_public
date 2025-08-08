#!/bin/bash
# Enhanced Upgrade Script Template
# This script can automatically install files based on the manifest
# Place this file in your upgrade package as upgrade.sh

set -e  # Exit on any error

echo "Starting enhanced upgrade process..."

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "Script directory: $SCRIPT_DIR"

# Define destination mappings for special keywords
declare -A DESTINATION_MAP=(
    ["SYSTEM"]="/usr/local/bin/"
    ["WEBSERVER"]="/root/p900webserver/"
    ["MASTER"]="/usr/local/bin/"
    ["CONFIG"]="/etc/p900/"
    ["BACKUP"]="/root/p900backups/"
    ["LOGS"]="/var/log/p900/"
    ["SCRIPT"]="SCRIPT_ONLY"
)

# Function to validate manifest and get file destinations
validate_and_parse_manifest() {
    local manifest_path="$SCRIPT_DIR/manifest.txt"
    
    if [ ! -f "$manifest_path" ]; then
        echo "No manifest file found, using manual installation"
        return 1
    fi
    
    echo "Found manifest file, parsing destinations..."
    
    while IFS= read -r line; do
        # Skip empty lines and comments
        if [[ -z "$line" || "$line" =~ ^[[:space:]]*# ]]; then
            continue
        fi
        
        # Parse line: filename sha256_hash destination
        read -r filename expected_hash destination <<< "$line"
        
        if [ -z "$filename" ] || [ -z "$expected_hash" ]; then
            echo "Warning: Invalid manifest line: $line"
            continue
        fi
        
        local file_path="$SCRIPT_DIR/$filename"
        
        # Check if file exists
        if [ ! -f "$file_path" ]; then
            echo "ERROR: File $filename listed in manifest but not found"
            return 1
        fi
        
        # Validate hash
        local actual_hash=$(sha256sum "$file_path" | awk '{print $1}')
        if [ "$actual_hash" != "$expected_hash" ]; then
            echo "ERROR: Hash mismatch for $filename"
            return 1
        fi
        
        echo "✓ $filename validated"
        
        # Determine destination path
        local dest_path=""
        if [ -n "$destination" ]; then
            if [[ "$destination" == SCRIPT_ONLY ]]; then
                echo "  - $filename: Script file (not installed)"
                continue
            elif [[ -v DESTINATION_MAP["$destination"] ]]; then
                dest_path="${DESTINATION_MAP[$destination]}"
            else
                dest_path="$destination"
            fi
        else
            # Default destinations based on file type
            case "$filename" in
                *p900master*) dest_path="/usr/local/bin/" ;;
                *p900webserver*) dest_path="/root/p900webserver/" ;;
                *.zip) dest_path="/tmp/extracted/" ;;
                *.sh|*.py) dest_path="/usr/local/bin/" ;;
                *.json|*.conf|*.config) dest_path="/etc/p900/" ;;
                *) dest_path="/tmp/installed/" ;;
            esac
        fi
        
        # Create destination directory
        mkdir -p "$dest_path"
        
        # Install file
        if [[ "$filename" == *.zip ]]; then
            echo "  - Installing $filename to $dest_path"
            unzip -o "$file_path" -d "$dest_path"
        else
            echo "  - Installing $filename to $dest_path"
            cp "$file_path" "$dest_path"
            chmod +x "$dest_path/$filename" 2>/dev/null || true
        fi
        
    done < "$manifest_path"
    
    echo "All files from manifest installed successfully"
    return 0
}

# Function for manual installation (fallback)
manual_installation() {
    echo "Performing manual installation..."
    
    # Check if required files exist
    if [ ! -f "$SCRIPT_DIR/p900master.zip" ]; then
        echo "ERROR: p900master.zip not found in package"
        return 1
    fi

    if [ ! -f "$SCRIPT_DIR/p900webserver.zip" ]; then
        echo "ERROR: p900webserver.zip not found in package"
        return 1
    fi

    # Install webserver files
    echo "Installing webserver files..."
    unzip -o "$SCRIPT_DIR/p900webserver.zip" -d /tmp/webserver_temp/
    cp -r /tmp/webserver_temp/* /root/p900webserver/
    chmod +x /root/p900webserver/manage.py
    rm -rf /tmp/webserver_temp/

    # Install master files
    echo "Installing master files..."
    unzip -o "$SCRIPT_DIR/p900master.zip" -d /tmp/master_temp/
    cp -r /tmp/master_temp/* /usr/local/bin/
    chmod +x /usr/local/bin/p900master
    rm -rf /tmp/master_temp/
}

# Main installation logic
echo "Starting file installation..."

# Try enhanced manifest-based installation first
if validate_and_parse_manifest; then
    echo "Enhanced manifest installation completed"
else
    echo "Falling back to manual installation"
    manual_installation
fi

# Example: Run database migrations
echo "Running database migrations..."
cd /root/p900webserver
python manage.py migrate --noinput

# Example: Restart services
echo "Restarting services..."
systemctl restart p900master || echo "Warning: Could not restart p900master"
systemctl restart p900webserver || echo "Warning: Could not restart p900webserver"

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