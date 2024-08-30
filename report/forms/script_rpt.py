from django import forms
from notification.forms.notication_form import GroupedModelChoiceField
from hardware.models import DeviceInputs, DeviceOutputs, DeviceReaders
from script.models import Script


class ScriptRptForm(forms.Form):
    """
    Script report form.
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
    script = forms.ModelMultipleChoiceField(
        queryset=Script.objects.all(),
        widget=forms.SelectMultiple(),
        label="Scripts",
        required=False,
    )
    # script = forms.ModelChoiceField(queryset = Script.objects.all(), required = False, label = 'Script')

    class Meta:
        fields = "__all__"
