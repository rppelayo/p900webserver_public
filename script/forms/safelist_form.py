from django import forms
from script.models import Safelist

class SafelistForm(forms.ModelForm):
    ip_addr = forms.CharField(widget = forms.widgets.TextInput, label = "IP Address")
    class Meta:
        model = Safelist
        fields = '__all__'

    # def clean_name(self):  # Validates the IP Name Field
    #     ip_name = self.cleaned_data.get('name')
    #     for instance in Safelist.objects.all():
    #         if instance.name == ip_name:
    #             raise forms.ValidationError(ip_name + ' is already added')
    #
    #     if ip_name == "":
    #         raise forms.ValidationError('This field cannot be left blank')
    #     return ip_name
    #
    # def clean_ip_addr(self):  # Validates the IP Name Field
    #     ip_address = self.cleaned_data.get('ip_addr')
    #     for instance in Safelist.objects.all():
    #         if instance.ip_addr == ip_address:
    #             raise forms.ValidationError(ip_address + ' is already added')
    #
    #     return ip_address


    def save(self, commit = True):
        safelist = super(SafelistForm, self).save(commit = False)
        safelist.ip_addr = self.cleaned_data['ip_addr']
        
        if commit:
            safelist.save()
        return safelist
    
    