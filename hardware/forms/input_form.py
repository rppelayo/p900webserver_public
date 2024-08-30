from django import forms
from hardware.models import EventAction, DeviceInputs, DeviceInputsAction

# from hardware.models import DeviceInputs
from script.models import Script


class InputEventActionForm(forms.ModelForm):
    alarm_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(),
        to_field_name="event_action_id",
        required=False,
        label="Alarm Activated",
    )
    restore_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(),
        to_field_name="event_action_id",
        required=False,
        label="Restore",
    )
    fault_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(),
        to_field_name="event_action_id",
        required=False,
        label="Fault",
    )
    # global_alarm_eventact = forms.ModelChoiceField(queryset = EventAction.objects.all(), to_field_name = 'event_action_id', required = False, label = 'Global Alarm')
    # global_restore_eventact = forms.ModelChoiceField(queryset = EventAction.objects.all(), to_field_name = 'event_action_id', required = False, label = 'Global Restore')
    # global_fault_eventact = forms.ModelChoiceField(queryset = EventAction.objects.all(), to_field_name = 'event_action_id', required = False, label = 'Global Fault')

    class Meta:
        model = DeviceInputs
        # fields = ['alarm_eventact', 'restore_eventact', 'fault_eventact', 'global_alarm_eventact', 'global_restore_eventact', 'global_fault_eventact']
        fields = ["alarm_eventact", "restore_eventact", "fault_eventact"]


class InputScriptForm(forms.ModelForm):
    RADIO_CHOICES = [(0, "Event Action"), (1, "Script")]

    alarm_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )
    restore_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )
    fault_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )

    alarm_script = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Alarm"
    )
    restore_script = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Restore"
    )
    fault_script = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Fault"
    )

    alarm_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Alarm"
    )
    restore_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Restore"
    )
    fault_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Fault"
    )

    class Meta:
        model = DeviceInputsAction
        fields = [
            "alarm_action",
            "restore_action",
            "fault_action",
            "alarm_script",
            "restore_script",
            "fault_script",
            "alarm_prescript",
            "restore_prescript",
            "fault_prescript",
        ]


# class InputsForm(forms.ModelForm):
#    # device_zone = forms.IntegerField(widget = forms.widgets.HiddenInput, label = "")

#    class Meta:
#        model = DeviceInputs
#        exclude = ['input_status', 'input_online_control']
#        #fields = '__all__'

#    def save(self, commit = True):
#        inputs = super(InputsForm, self).save(commit = False)
#        fields = self.cleaned_data
#        #print(fields)
#        for field in self.base_fields:
#            field_data = self.cleaned_data[field]
#            if field_data == None:
#                fields[field] = 0
#            else:
#                fields[field] = field_data

#        inputs.input_update = 1
#        if commit:
#            inputs.save()
#        return inputs

# class ArmInputForm(forms.ModelForm):
##    name = forms.CharField(widget = forms.widgets.HiddenInput)
#    class Meta:
#        model = DeviceInputs
#        fields = ['name', 'device_zone', 'input_update', 'input_online_control']

#    def save(self, commit = True):
#        inputs = super(ArmInputForm, self).save(commit = False)

#        inputs.input_update = 2
#        #print(schedule.name)
#        if commit:
#            inputs.save()
#        return inputs
