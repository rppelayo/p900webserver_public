from django import forms
from cardholder.models import Uag, Cardholder
from hardware.models import DeviceReaders


class UagBasicRptForm(forms.Form):
    ch = forms.ModelChoiceField(
        queryset=Cardholder.objects.all(),
        widget=forms.Select(),
        label="Cardholder",
        required=False,
    )
    uag = forms.ModelMultipleChoiceField(
        queryset=Uag.objects.exclude(name=""),
        widget=forms.SelectMultiple(),
        label="UAG",
        required=False,
    )

    class Meta:
        fields = "__all__"


class UagDetailRptForm(UagBasicRptForm):
    uag = forms.ModelChoiceField(
        queryset=Uag.objects.exclude(name=""),
        widget=forms.Select(),
        label="UAG",
        required=False,
    )
    device = forms.ModelChoiceField(
        queryset=DeviceReaders.objects.all().order_by("id"),
        widget=forms.Select(),
        label="Devices",
        required=False,
    )

    class Meta:
        fields = "__all__"
