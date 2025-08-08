from django import forms
from script.models import UpgradePackage
import os

class UpgradePackageForm(forms.ModelForm):
    class Meta:
        model = UpgradePackage
        fields = ["name", "package_file"]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter package name'}),
            'package_file': forms.FileInput(attrs={'class': 'form-control', 'accept': '.tar.gz,.tgz'})
        }
    
    def clean_package_file(self):
        """Validate that the uploaded file is a valid tar.gz archive"""
        package_file = self.cleaned_data.get('package_file')
        if not package_file:
            raise forms.ValidationError("Please select a package file")
        
        # Check file extension
        filename = package_file.name.lower()
        if not (filename.endswith('.tar.gz') or filename.endswith('.tgz')):
            raise forms.ValidationError("Package must be a .tar.gz or .tgz file")
        
        # Check file size (max 100MB)
        if package_file.size > 100 * 1024 * 1024:
            raise forms.ValidationError("Package file size must be less than 100MB")
        
        return package_file 