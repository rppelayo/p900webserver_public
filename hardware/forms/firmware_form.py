from django import forms
from hardware.models import Firmware
from django.shortcuts import redirect

#from uploads.core.models import Firmware

class FirmwareForm(forms.ModelForm):
    class Meta:
        model = Firmware
        fields = ['path']
        
    