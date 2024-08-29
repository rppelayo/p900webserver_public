from django import forms
from script.models import Script
from django.shortcuts import redirect
#from uploads.core.models import Script

class ScriptForm(forms.ModelForm):
    class Meta:
        model = Script
        fields = ['name', 'script_path']
        
    