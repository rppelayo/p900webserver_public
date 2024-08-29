#from django import forms
#from hardware.models import DeviceOutputs
#from setting.models import AccessSchedules

#class OutputsForm(forms.ModelForm):
    
#    class Meta:
#        model = DeviceOutputs
#        exclude = ['output_status', 'output_online_control']
#        #fields = '__all__'
        
#    def save(self, commit = True):
#        outputs = super(OutputsForm, self).save(commit = False)
#        fields = self.cleaned_data
#        #print(fields)
#        for field in self.base_fields:
#            field_data = self.cleaned_data[field]
#            if field_data == None:
#                fields[field] = 0
#            else:
#                fields[field] = field_data
                
#        outputs.output_update = 1
#        if commit:
#            outputs.save()
#        return outputs

#class ArmOutputForm(forms.ModelForm):
##    name = forms.CharField(widget = forms.widgets.HiddenInput)
#    class Meta:
#        model = DeviceOutputs
#        fields = ['name', 'device_zone', 'output_update', 'output_online_control']

#    def save(self, commit = True):
#        outputs = super(ArmOutputForm, self).save(commit = False)
        
#        outputs.output_update = 2
#        #print(schedule.name)
#        if commit:
#            outputs.save()
#        return outputs