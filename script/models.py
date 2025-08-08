from django.db import models
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils import timezone
import os
import tarfile
import hashlib
import json

import_storage = FileSystemStorage(location=settings.SCRIPT_UPLOAD_STORAGE)
upgrade_storage = FileSystemStorage(location=settings.FIRMWARE_UPGRADE_STORAGE_ROOT)


class Script(models.Model):
    name = models.CharField("Script Name", max_length=255, unique=True)
    script_path = models.FileField(storage=import_storage)
    script_id = models.IntegerField("Script ID", unique=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    execution_time = models.DurationField("Execution Time (Sec)", null=True, blank=True)

    def __str__(self):
        return self.name


class UpgradePackage(models.Model):
    """Model for handling upgrade packages (.tar.gz files)"""
    name = models.CharField("Package Name", max_length=255)
    package_file = models.FileField(storage=upgrade_storage, upload_to="upgrade_packages/")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50, default="pending", choices=[
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed")
    ])
    manifest_data = models.JSONField(null=True, blank=True)
    upgrade_log = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.status})"
    
    def extract_package(self):
        """Extract the upgrade package to a temporary directory"""
        if not self.package_file:
            raise ValueError("No package file uploaded")
        
        # Create extraction directory
        extract_dir = os.path.join(settings.FIRMWARE_UPGRADE_STORAGE_ROOT, f"extract_{self.id}")
        os.makedirs(extract_dir, exist_ok=True)
        
        # Extract the tar.gz file
        with tarfile.open(self.package_file.path, 'r:gz') as tar:
            tar.extractall(extract_dir)
        
        return extract_dir
    
    def validate_manifest(self, extract_dir):
        """Validate files against manifest if present"""
        manifest_path = os.path.join(extract_dir, "manifest.txt")
        if not os.path.exists(manifest_path):
            return True, "No manifest file found, skipping validation"
        
        try:
            with open(manifest_path, 'r') as f:
                manifest_content = f.read()
            
            # Parse manifest (format: filename sha256_hash)
            manifest_entries = {}
            for line in manifest_content.strip().split('\n'):
                if line.strip():
                    parts = line.strip().split()
                    if len(parts) >= 2:
                        filename = parts[0]
                        expected_hash = parts[1]
                        manifest_entries[filename] = expected_hash
            
            # Validate each file
            validation_errors = []
            for filename, expected_hash in manifest_entries.items():
                file_path = os.path.join(extract_dir, filename)
                if not os.path.exists(file_path):
                    validation_errors.append(f"File {filename} listed in manifest but not found")
                    continue
                
                # Calculate SHA256 hash
                with open(file_path, 'rb') as f:
                    file_hash = hashlib.sha256(f.read()).hexdigest()
                
                if file_hash != expected_hash:
                    validation_errors.append(f"Hash mismatch for {filename}")
            
            if validation_errors:
                return False, f"Manifest validation failed: {'; '.join(validation_errors)}"
            
            return True, "Manifest validation passed"
            
        except Exception as e:
            return False, f"Error reading manifest: {str(e)}"
    
    def find_upgrade_script(self, extract_dir):
        """Find the upgrade script in the extracted package"""
        script_candidates = ["upgrade.sh", "install.sh", "upgrade.py", "install.py"]
        
        for script_name in script_candidates:
            script_path = os.path.join(extract_dir, script_name)
            if os.path.exists(script_path):
                return script_path
        
        return None


class Safelist(models.Model):
    name = models.CharField(max_length=255, unique=True, null=True, blank=True)
    ip_addr = models.GenericIPAddressField(unique=True)

    def __str__(self):
        return self.ip_addr


class CardReader(models.Model):
    card_id = models.CharField(blank=True, max_length=32)
    reader_type = models.SmallIntegerField()
    reader_id = models.SmallIntegerField()
    event_time = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.card_id


class Transaction(models.Model):
    reader_id = models.SmallIntegerField()
    card_id = models.CharField(blank=True, max_length=32)
    event_time = models.DateTimeField(default=timezone.now)
    access_type = models.SmallIntegerField()

    def __str__(self):
        return self.card_id


class DestinatedReader(models.Model):
    card_id = models.CharField(blank=True, max_length=32)
    destinated_reader_id = models.SmallIntegerField()
    type = models.SmallIntegerField()

    def __str__(self):
        return self.card_id
