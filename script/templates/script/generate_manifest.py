#!/usr/bin/env python3
"""
Enhanced Manifest Generator
Generates manifest files with destination paths for upgrade packages
"""

import os
import hashlib
import argparse
from pathlib import Path

# Default destination mappings
DEFAULT_DESTINATIONS = {
    'p900master': '/usr/local/bin/',
    'p900webserver': '/root/p900webserver/',
    'config': '/etc/p900/',
    'backup': '/root/p900backups/',
    'logs': '/var/log/p900/',
    'script': 'SCRIPT_ONLY',
    'system': '/usr/local/bin/',
}

# File type to destination mappings
FILE_TYPE_DESTINATIONS = {
    '.zip': '/tmp/extracted/',
    '.sh': '/usr/local/bin/',
    '.py': '/usr/local/bin/',
    '.json': '/etc/p900/',
    '.conf': '/etc/p900/',
    '.config': '/etc/p900/',
    '.log': '/var/log/p900/',
}

def calculate_file_hash(file_path):
    """Calculate SHA256 hash of a file"""
    hash_sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

def determine_destination(filename, custom_destinations=None):
    """Determine destination path for a file"""
    if custom_destinations and filename in custom_destinations:
        return custom_destinations[filename]
    
    # Check for special keywords in filename
    filename_lower = filename.lower()
    for keyword, dest in DEFAULT_DESTINATIONS.items():
        if keyword in filename_lower:
            return dest
    
    # Check file extension
    file_ext = Path(filename).suffix.lower()
    if file_ext in FILE_TYPE_DESTINATIONS:
        return FILE_TYPE_DESTINATIONS[file_ext]
    
    # Default destination
    return '/tmp/installed/'

def generate_manifest(directory, output_file='manifest.txt', custom_destinations=None):
    """Generate manifest file with destination paths"""
    
    manifest_lines = []
    manifest_lines.append("# Enhanced Manifest File")
    manifest_lines.append("# Format: filename sha256_hash destination_path")
    manifest_lines.append("")
    
    # Process all files in directory
    for file_path in Path(directory).iterdir():
        if file_path.is_file():
            filename = file_path.name
            
            # Skip manifest file itself
            if filename == 'manifest.txt':
                continue
            
            # Calculate hash
            file_hash = calculate_file_hash(file_path)
            
            # Determine destination
            destination = determine_destination(filename, custom_destinations)
            
            # Add to manifest
            manifest_lines.append(f"{filename} {file_hash} {destination}")
    
    # Write manifest file
    with open(output_file, 'w') as f:
        f.write('\n'.join(manifest_lines))
    
    print(f"Generated manifest: {output_file}")
    print(f"Processed {len(manifest_lines) - 4} files")  # Subtract header lines
    
    return output_file

def main():
    parser = argparse.ArgumentParser(description='Generate enhanced manifest file')
    parser.add_argument('directory', help='Directory containing files to include in manifest')
    parser.add_argument('-o', '--output', default='manifest.txt', help='Output manifest file')
    parser.add_argument('-d', '--destinations', help='Custom destinations file (JSON format)')
    
    args = parser.parse_args()
    
    # Load custom destinations if provided
    custom_destinations = None
    if args.destinations and os.path.exists(args.destinations):
        import json
        with open(args.destinations, 'r') as f:
            custom_destinations = json.load(f)
    
    # Generate manifest
    generate_manifest(args.directory, args.output, custom_destinations)

if __name__ == "__main__":
    main() 