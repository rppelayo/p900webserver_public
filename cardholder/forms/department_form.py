from django import forms
from cardholder.models import Department, Uag


class DepartmentForm(forms.ModelForm):
    name = forms.CharField(widget=forms.widgets.TextInput, label="Department Name")
    description = forms.CharField(
        widget=forms.widgets.TextInput, label="Department Description"
    )
    uags = forms.ModelMultipleChoiceField(
        queryset=Uag.objects.exclude(name=""),
        widget=forms.SelectMultiple(),
        label="User Access Group",
        required=False,
    )

    class Meta:
        model = Department
        fields = ["name", "description", "uags"]

    def clean_uags(self):
        if len(self.cleaned_data["uags"]) > 4:
            raise forms.ValidationError(
                "Maximum 4 user access groups per department only can be selected!"
            )
        return self.cleaned_data["uags"]
