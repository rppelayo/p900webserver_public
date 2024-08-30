from django import forms
from hardware.models import ControllerGroups, DeviceReaders, DeviceInputs, DeviceOutputs


class GroupsForm(forms.ModelForm):
    description = forms.CharField(widget=forms.widgets.HiddenInput, required=False)
    reader_id = forms.ModelMultipleChoiceField(
        queryset=DeviceReaders.objects.filter(is_active=True).order_by("id"),
        widget=forms.CheckboxSelectMultiple(),
        label="All Reader Member",
        required=False,
    )
    input_id = forms.ModelMultipleChoiceField(
        queryset=DeviceInputs.objects.filter(is_active=True).order_by("id"),
        widget=forms.CheckboxSelectMultiple(),
        label="All Input Member",
        required=False,
    )
    output_id = forms.ModelMultipleChoiceField(
        queryset=DeviceOutputs.objects.filter(is_active=True).order_by("id"),
        widget=forms.CheckboxSelectMultiple(),
        label="All Output Member",
        required=False,
    )

    class Meta:
        model = ControllerGroups
        fields = "__all__"

    def save(self, commit=True):
        groups = super(GroupsForm, self).save(commit=False)
        groups.description = self.cleaned_data["name"]
        if commit:
            groups.save()
            if "reader_id" in list(self.cleaned_data.keys()):
                groups.reader_id = self.cleaned_data["reader_id"]
                groups.input_id = self.cleaned_data["input_id"]
            groups.output_id = self.cleaned_data["output_id"]
            # print(groups)
        return groups


class FireGroupsForm(forms.ModelForm):
    description = forms.CharField(widget=forms.widgets.HiddenInput, required=False)
    reader_id = forms.ModelMultipleChoiceField(
        queryset=DeviceReaders.objects.order_by("id"),
        widget=forms.CheckboxSelectMultiple(),
        label="All Reader Member",
        required=False,
    )
    input_id = forms.ModelMultipleChoiceField(
        queryset=DeviceInputs.objects.order_by("id"),
        widget=forms.CheckboxSelectMultiple(),
        label="All Input Member",
        required=False,
    )
    output_id = forms.ModelMultipleChoiceField(
        queryset=DeviceOutputs.objects.exclude(id__gte=13)
        .filter(is_active=True)
        .order_by("id"),
        widget=forms.CheckboxSelectMultiple(),
        label="Master Output Member",
        required=False,
    )
    output_module1 = forms.ModelMultipleChoiceField(
        queryset=DeviceOutputs.objects.filter(
            id__range=(13, 24), is_active=True
        ).order_by("id"),
        widget=forms.CheckboxSelectMultiple(),
        label="Module 1 Output Member",
        required=False,
    )
    output_module2 = forms.ModelMultipleChoiceField(
        queryset=DeviceOutputs.objects.filter(
            id__range=(25, 36), is_active=True
        ).order_by("id"),
        widget=forms.CheckboxSelectMultiple(),
        label="Module 2 Output Member",
        required=False,
    )
    output_module3 = forms.ModelMultipleChoiceField(
        queryset=DeviceOutputs.objects.filter(
            id__range=(37, 48), is_active=True
        ).order_by("id"),
        widget=forms.CheckboxSelectMultiple(),
        label="Module 3 Output Member",
        required=False,
    )

    class Meta:
        model = ControllerGroups
        fields = "__all__"

    def save(self, commit=True):
        groups = super(FireGroupsForm, self).save(commit=False)
        groups.description = self.cleaned_data["name"]
        groups.output_id = (
            self.cleaned_data["output_id"]
            | self.cleaned_data["output_module1"]
            | self.cleaned_data["output_module2"]
            | self.cleaned_data["output_module3"]
        )

        if commit:
            groups.save()
            if "reader_id" in list(self.cleaned_data.keys()):
                groups.reader_id = self.cleaned_data["reader_id"]
                groups.input_id = self.cleaned_data["input_id"]
            groups.output_id = (
                self.cleaned_data["output_id"]
                | self.cleaned_data["output_module1"]
                | self.cleaned_data["output_module2"]
                | self.cleaned_data["output_module3"]
            )
            # print(groups.output_id)
            # print(groups)

        return groups
