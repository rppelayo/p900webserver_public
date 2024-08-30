from django import forms
from notification.forms.notication_form import GroupedModelChoiceField
from hardware.models import DeviceInputs, DeviceOutputs, DeviceReaders
from script.models import Script

API_CHOICES = (
    ("devicestatus", "Device Status"),
    ("onlinecontrol", "Device Online Control"),
    ("lastevent", "Device Last Event"),
    ("addevent", "Create Event"),
    ("addcardreader", "Create Card Reader Data"),
    ("checkcardreader", "Check Card Reader Data"),
    ("destinatedreader", "Check Destinated Reader"),
    ("addtransaction", "Add Transaction"),
    ("checktransaction", "Check Transaction"),
    ("readersetting", "Get Device Setting"),
)


class ApiRptForm(forms.Form):
    """
    API report form.
    """

    # from_date = forms.DateField(widget = forms.widgets.DateInput, required = False)
    # to_date = forms.DateField(widget = forms.widgets.DateInput, required = False)
    from_date = forms.DateTimeField(widget=forms.widgets.DateTimeInput, required=False)
    to_date = forms.DateTimeField(widget=forms.widgets.DateTimeInput, required=False)
    rd = forms.ModelMultipleChoiceField(
        queryset=DeviceReaders.objects.all().order_by("id"),
        widget=forms.SelectMultiple(),
        label="Readers",
        required=False,
    )
    input = forms.ModelMultipleChoiceField(
        queryset=DeviceInputs.objects.all().order_by("id"),
        widget=forms.SelectMultiple(),
        label="Inputs",
        required=False,
    )
    output = forms.ModelMultipleChoiceField(
        queryset=DeviceOutputs.objects.all().order_by("id"),
        widget=forms.SelectMultiple(),
        label="Outputs",
        required=False,
    )
    csn_value = forms.CharField(
        widget=forms.widgets.TextInput,
        required=False,
        label="Card ID",
        help_text="Enter any value in card serial number.",
    )
    api = forms.MultipleChoiceField(
        choices=API_CHOICES, widget=forms.SelectMultiple(), label="APIs", required=False
    )

    class Meta:
        fields = "__all__"
