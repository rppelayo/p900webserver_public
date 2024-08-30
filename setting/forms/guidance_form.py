from django import forms
from setting.models import Guidance


class NewGuidanceForm(forms.ModelForm):
    name = forms.CharField(widget=forms.widgets.TextInput, label="Guidance Name")
    guide_memo = forms.CharField(
        widget=forms.widgets.Textarea, label="Guidance Memo", required=False
    )

    class Meta:
        model = Guidance
        fields = ["name", "guide_memo"]
