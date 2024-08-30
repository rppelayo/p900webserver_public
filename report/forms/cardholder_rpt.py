from django import forms
from cardholder.models import Department

# criteria_choices = (
#    (None, "---------"),
#    ("start_id", "Starting ID"),
#    ("end_id", "Ending ID"),
# )


class CardholderRptForm(forms.Form):
    """
    Cardholder report form.
    """

    filter_criteria = forms.CharField(widget=forms.HiddenInput(), required=False)
    ch_department = forms.ModelChoiceField(
        queryset=Department.objects.all(), required=False, label="Department"
    )
    csn_value = forms.CharField(
        widget=forms.widgets.TextInput,
        required=False,
        label="Card ID",
        help_text="Enter any value in card serial number.",
    )

    class Meta:
        fields = "__all__"

    def clean(self):
        cleaned_data = super(
            CardholderRptForm, self
        ).clean()  # maintain validation logic in parent classes
        criteria = cleaned_data.get("filter_criteria")
        department = cleaned_data.get("ch_department")
        csn = cleaned_data.get("csn_value")

        if criteria:
            if criteria == "department":
                if not department:
                    raise forms.ValidationError("Please choose department.")

            elif criteria == "csn":
                if not csn:
                    raise forms.ValidationError("Please enter card ID.")
        return cleaned_data
