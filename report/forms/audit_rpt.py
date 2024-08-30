from django import forms
from useracc.models import Users

activity_choices = (
    (None, "---------"),
    ("Create", "Create"),
    ("Update", "Update"),
    ("Delete", "Delete"),
    ("Others", "Others"),
)


class AuditRptForm(forms.Form):
    """
    Audit report form.
    """

    from_date = forms.DateTimeField(
        widget=forms.widgets.DateTimeInput, required=False, label="Start Date"
    )
    to_date = forms.DateTimeField(
        widget=forms.widgets.DateTimeInput, required=False, label="End Date"
    )
    user = forms.ModelChoiceField(
        queryset=Users.objects.all(), required=False, label="User"
    )
    activity = forms.ChoiceField(
        choices=activity_choices, required=False, label="Activity"
    )

    class Meta:
        fields = "__all__"
