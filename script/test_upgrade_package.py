#!/usr/bin/env python3
"""
Test script for the upgrade package system
This script creates a sample upgrade package for testing
"""

import os
import tarfile
import tempfile
import hashlib
import subprocess

def create_sample_upgrade_package():
    """Create a sample upgrade package for testing"""
    
    # Create temporary directory for package contents
    with tempfile.TemporaryDirectory() as temp_dir:
        print(f"Creating sample upgrade package in {temp_dir}")
        
        # Create sample upgrade script
        upgrade_script = """#!/bin/bash
echo "Sample upgrade script executed"
echo "This is a test upgrade package"
echo "Package contents:"
ls -la
echo "Upgrade completed successfully"
"""
        
        with open(os.path.join(temp_dir, "upgrade.sh"), "w") as f:
            f.write(upgrade_script)
        
        # Make script executable
        os.chmod(os.path.join(temp_dir, "upgrade.sh"), 0o755)
        
        # Create sample files
        sample_files = {
            "p900master.zip": "Sample master firmware file",
            "p900webserver.zip": "Sample webserver files",
            "config.json": '{"version": "1.0", "description": "Sample config"}'
        }
        
        for filename, content in sample_files.items():
            with open(os.path.join(temp_dir, filename), "w") as f:
                f.write(content)
        
        # Create manifest file
        manifest_content = []
        for filename in os.listdir(temp_dir):
            filepath = os.path.join(temp_dir, filename)
            if os.path.isfile(filepath):
                with open(filepath, 'rb') as f:
                    file_hash = hashlib.sha256(f.read()).hexdigest()
                manifest_content.append(f"{filename} {file_hash}")
        
        with open(os.path.join(temp_dir, "manifest.txt"), "w") as f:
            f.write("\n".join(manifest_content))
        
        # Create the tar.gz package
        package_name = "sample_upgrade_package.tar.gz"
        with tarfile.open(package_name, "w:gz") as tar:
            for filename in os.listdir(temp_dir):
                filepath = os.path.join(temp_dir, filename)
                tar.add(filepath, arcname=filename)
        
        print(f"Created sample upgrade package: {package_name}")
        print("Package contents:")
        with tarfile.open(package_name, "r:gz") as tar:
            for member in tar.getmembers():
                print(f"  - {member.name}")
        
        print("\nTo test the upgrade package system:")
        print("1. Upload this package through the web interface")
        print("2. Check the upgrade logs for execution results")
        print("3. Verify the package was processed correctly")

if __name__ == "__main__":
    create_sample_upgrade_package() 