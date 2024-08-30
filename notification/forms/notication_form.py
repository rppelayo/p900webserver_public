from django import forms
from notification.models import Notifications, NotificationDetails
from general.models import EventType
from django.db.models import Count
from itertools import chain
from hardware.models import *
from setting.models import AccessSchedules


class NotificationForm(forms.ModelForm):
    # name = forms.CharField(widget = forms.widgets.TextInput, label = "Name")
    # description = forms.CharField(widget = forms.widgets.TextInput, label = "Description", required = False)
    class Meta:
        model = Notifications
        fields = "__all__"


class GroupedModelChoiceField(forms.ModelChoiceField):

    # def __init__(self, queryset, empty_label = '---------', required = True, widget = None, label = None, initial = None, help_text = '', to_field_name = None, limit_choices_to = None, group_col = None, *args, **kwargs):
    #    self.group_col = group_col
    #    super(GroupedModelChoiceField, self).__init__(queryset, empty_label, required, widget, label, initial, help_text, to_field_name, limit_choices_to, *args, **kwargs)
    def __init__(
        self,
        queryset,
        empty_label="---------",
        cache_choices=None,
        required=True,
        widget=None,
        label=None,
        initial=None,
        help_text="",
        to_field_name=None,
        limit_choices_to=None,
        group_col=None,
        *args,
        **kwargs
    ):
        self.group_col = group_col
        try:
            return super().__init__(
                queryset,
                empty_label,
                cache_choices,
                required,
                widget,
                label,
                initial,
                help_text,
                to_field_name,
                limit_choices_to,
                *args,
                **kwargs
            )
        except:
            pass

    def optgroup_from_instance(self, obj):
        return getattr(obj, self.group_col)

    def __choice_from_instance__(self, obj):
        return (obj.id, self.label_from_instance(obj))

    def _get_choices(self):
        if not self.queryset:
            return []

        all_choices = []
        if self.empty_label:
            current_optgroup = ""
            current_optgroup_choices = [("", self.empty_label)]
        else:
            current_optgroup = self.optgroup_from_instance(self.queryset[0])
            current_optgroup_choices = []

        for item in self.queryset:
            optgroup_from_instance = self.optgroup_from_instance(item)
            if current_optgroup != optgroup_from_instance:
                all_choices.append((current_optgroup, current_optgroup_choices))
                current_optgroup_choices = []
                current_optgroup = optgroup_from_instance
            current_optgroup_choices.append(self.__choice_from_instance__(item))

        all_choices.append((current_optgroup, current_optgroup_choices))

        return all_choices

    choices = property(_get_choices, forms.ChoiceField._set_choices)


class NotificationDetailsForm(forms.ModelForm):
    try:
        eventtype_id = GroupedModelChoiceField(
            queryset=EventType.objects.order_by("event_source"),
            group_col="event_source",
            label="Event Type",
        )
    except:
        pass
    event_source = forms.IntegerField(widget=forms.widgets.HiddenInput)
    source_id = forms.IntegerField(widget=forms.widgets.HiddenInput)
    rd = forms.ModelChoiceField(
        queryset=DeviceReaders.objects.all().order_by("id"),
        label="Devices",
        required=False,
    )
    input = forms.ModelChoiceField(
        queryset=DeviceInputs.objects.all().order_by("id"),
        label="Devices",
        required=False,
    )
    output = forms.ModelChoiceField(
        queryset=DeviceOutputs.objects.all().order_by("id"),
        label="Devices",
        required=False,
    )
    schedule_id = forms.ModelChoiceField(
        queryset=AccessSchedules.objects.exclude(name=""), label="Schedule"
    )
    method = forms.IntegerField(widget=forms.HiddenInput())

    class Meta:
        model = NotificationDetails
        fields = "__all__"

    def clean(self):
        schedule_id = self.cleaned_data.get("schedule_id")
        if schedule_id:
            self.cleaned_data["schedule_id"] = AccessSchedules.objects.get(
                name=schedule_id
            ).id
            # print(self.cleaned_data)
        return self.cleaned_data

    # def save(self, commit = True):
    #    notidetails = super(self, NotificationDetailsForm).save(commit = False)
    #    eventtype_id = self.cleaned_data['eventtype_id']
    #    rd = self.cleaned_data['rd']
    #    input = self.cleaned_data['input']
    #    output = self.cleaned_data['output']
    #    event_source = eventtype_id.event_source
    #    if event_source == "Controller":
    #        notidetails.event_source = 1
    #        notidetails.source_id = 1
    #    elif event_source == "Input":
    #        notidetails.event_source = 2
    #        notidetails.source_id = input
    #    elif event_source == "Output":
    #        notidetails.event_source = 3
    #        notidetails.source_id = output
    #    else:
    #        notidetails.event_source = 4
    #        notidetails.source_id = rd
    #    if commit:
    #        notidetails.save()
    #    return notidetails
