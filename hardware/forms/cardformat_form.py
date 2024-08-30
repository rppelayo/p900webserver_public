from django import forms
from hardware.models import CardFormat


class CardFormatForm(forms.ModelForm):
    class Meta:
        model = CardFormat
        exclude = ["card_format_id", "description", "is_selected"]
