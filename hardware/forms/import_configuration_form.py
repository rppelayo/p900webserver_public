from django import forms
from hardware.models import DeviceInputs, DeviceOutputs, DeviceReaders
from django.shortcuts import redirect


class ImportConfigurationForm(forms.Form):
    file = forms.FileField()
