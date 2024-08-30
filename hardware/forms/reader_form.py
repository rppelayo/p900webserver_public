from django import forms
from hardware.models import EventAction, DeviceReaders, DeviceReadersAction
from script.models import Script

# from hardware.models import DeviceReaders, DeviceInputs


class ReaderEventActionForm(forms.ModelForm):
    grant_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(), required=False, label="Access Granted"
    )
    deny_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(), required=False, label="Access Denied"
    )
    guard_tour_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(), required=False, label="Guard Tour"
    )
    engineer_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(), required=False, label="Engineer"
    )
    vip_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(), required=False, label="VIP"
    )
    management_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(), required=False, label="Management"
    )
    dotl_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(), required=False, label="DOTL"
    )
    door_force_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(), required=False, label="Door Force Open"
    )
    dotl_restore_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(), required=False, label="DOTL Restore Action"
    )
    force_open_restore_eventact = forms.ModelChoiceField(
        queryset=EventAction.objects.all(),
        required=False,
        label="Forced Open Restore Action",
    )

    class Meta:
        model = DeviceReaders
        fields = [
            "grant_eventact",
            "deny_eventact",
            "guard_tour_eventact",
            "engineer_eventact",
            "vip_eventact",
            "management_eventact",
            "dotl_eventact",
            "door_force_eventact",
            "dotl_restore_eventact",
            "force_open_restore_eventact",
        ]


class ReaderScriptForm(forms.ModelForm):
    RADIO_CHOICES = [(0, "Event Action"), (1, "Script")]
    grant_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )
    deny_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )
    guard_tour_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )
    engineer_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )
    vip_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )
    management_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )
    dotl_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )
    door_force_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )
    dotl_restore_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )
    force_open_restore_action = forms.CharField(
        label="", widget=forms.RadioSelect(choices=RADIO_CHOICES)
    )

    grant_script = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Access Granted"
    )
    deny_script = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Access Denied"
    )
    guard_tour_script = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Guard Tour"
    )
    engineer_script = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Engineer"
    )
    vip_script = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="VIP"
    )
    management_script = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Management"
    )
    dotl_script = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="DOTL"
    )
    door_force_script = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Door Force Open"
    )
    dotl_restore_script = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="DOTL Restore Action"
    )
    force_open_restore_script = forms.ModelChoiceField(
        queryset=Script.objects.all(),
        required=False,
        label="Forced Open Restore Action",
    )

    grant_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Access Granted"
    )
    deny_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Access Denied"
    )
    guard_tour_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Guard Tour"
    )
    engineer_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Engineer"
    )
    vip_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="VIP"
    )
    management_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Management"
    )
    dotl_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="DOTL"
    )
    door_force_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="Door Force Open"
    )
    dotl_restore_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(), required=False, label="DOTL Restore Action"
    )
    force_open_restore_prescript = forms.ModelChoiceField(
        queryset=Script.objects.all(),
        required=False,
        label="Forced Open Restore Action",
    )

    class Meta:
        model = DeviceReadersAction
        fields = [
            "grant_action",
            "deny_action",
            "guard_tour_action",
            "engineer_action",
            "vip_action",
            "management_action",
            "dotl_action",
            "door_force_action",
            "dotl_restore_action",
            "force_open_restore_action",
            "grant_script",
            "deny_script",
            "guard_tour_script",
            "engineer_script",
            "vip_script",
            "management_script",
            "dotl_script",
            "door_force_script",
            "dotl_restore_script",
            "force_open_restore_script",
            "grant_prescript",
            "deny_prescript",
            "guard_tour_prescript",
            "engineer_prescript",
            "vip_prescript",
            "management_prescript",
            "dotl_prescript",
            "door_force_prescript",
            "dotl_restore_prescript",
            "force_open_restore_prescript",
        ]


# class ReadersForm(forms.ModelForm):
##    exit_button_input = forms.ModelChoiceField(queryset = DeviceInputs.objects.get(id = 1).device_zone, required = False)
##    reader_update = forms.IntegerField(widget = forms.widgets.HiddenInput, required = False, initial = 2)
#    class Meta:
#        model = DeviceReaders
#        exclude = ['reader_status','reader_type', 'reader_online_control']
#        #fields = '__all__'

#    def save(self, commit = True):
#        reader = super(ReadersForm, self).save(commit = False)
#        fields = self.cleaned_data
#        #print(fields)
#        for field in self.base_fields:
#            field_data = self.cleaned_data[field]
#            if field_data == None:
#                fields[field] = 0
#            else:
#                fields[field] = field_data

#        reader.reader_update = 1
#        if commit:
#            reader.save()
#        return reader

# class ArmReaderForm(forms.ModelForm):
##    name = forms.CharField(widget = forms.widgets.HiddenInput)
#    class Meta:
#        model = DeviceReaders
#        fields = ['name', 'device_zone', 'reader_update', 'reader_online_control']

#    def save(self, commit = True):
#        reader = super(ArmReaderForm, self).save(commit = False)

#        reader.reader_update = 2
#        #print(schedule.name)
#        if commit:
#            reader.save()
#        return reader
