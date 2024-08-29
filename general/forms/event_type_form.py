from django import forms
from general.models import EventType, EventCategories
from script.models import Script

class EventTypeForm(forms.ModelForm):
    #event_category_id = forms.ModelChoiceField(queryset = EventCategories.objects.all(), widget = forms.Select(), label = "Event Category")
    #controller_type = forms.CharField(widget = forms.widgets.HiddenInput, required = False, label = "")
    #device_zone = forms.IntegerField(widget = forms.widgets.HiddenInput, initial = 1, label = "")
    #system_alarm = forms.BooleanField(widget = forms.widgets.HiddenInput, required = False, label = "")
    #pre_script = forms.ModelChoiceField(queryset = Script.objects.all(), widget = forms.Select(), label = "Pre Script", required = False)
    class Meta:
        model = EventType
        #fields = ['event_message', 'pre_script']
        fields = ['event_message']
    
    #def clean_pre_script(self):
    #    pre_script = self.cleaned_data['pre_script']
    #    if pre_script:
    #        return pre_script.id
    #    else:
    #        return 0
    #def save(self, commit = True):
    #    eventtype = super(EventTypeForm, self).save(commit = False)
    #    script = self.cleaned_data['pre_script']
    #    script_id = (Script.objects.get(name = script)).id
    #    event_cat = self.cleaned_data['event_category_id']
    #    sys_alarm = self.cleaned_data['system_alarm']
    #    cat_id = (EventCategories.objects.get(name = event_cat)).id
    #    alarm_id = (EventCategories.objects.get(name = "Alarm")).id
    #    #print(cat_id)
    #    #print(alarm_id)
    #    if cat_id == alarm_id:
    #        sys_alarm = True
    #    else:
    #        sys_alarm = False
    #    #print(sys_alarm)
    #    #print(eventtype.event_category_id)
    #    eventtype.system_alarm = sys_alarm
        
    #    if commit:
    #        eventtype.save()
    #    return eventtype