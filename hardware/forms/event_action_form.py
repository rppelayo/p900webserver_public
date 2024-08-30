from django import forms
from hardware.models import EventAction, ControllerGroups

# from script.models import Script


class EventActionForm(forms.ModelForm):
    group_id = forms.ModelChoiceField(
        queryset=ControllerGroups.objects.exclude(group_id__range=(51, 54)).order_by(
            "id"
        ),
        label="Group",
    )
    event_action_id = forms.IntegerField(
        min_value=1,
        label="Event Action ID",
        widget=forms.widgets.NumberInput(attrs={"readonly": True}),
    )
    name = forms.CharField(
        widget=forms.widgets.TextInput(attrs={"required": True}), label="Name"
    )
    # script_id = forms.ModelChoiceField(queryset = Script.objects.order_by('id'), label = "Script")

    class Meta:
        model = EventAction
        # fields = '__all__'
        # fields = ['name', 'event_action_id', 'group_id', 'reader_command', 'input_command', 'output_command', 'script_id', 'send_host_event', 'send_terminal_event']
        fields = [
            "name",
            "event_action_id",
            "group_id",
            "reader_command",
            "input_command",
            "output_command",
            "send_host_event",
            "send_terminal_event",
        ]
