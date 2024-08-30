from django import forms
from hardware.models import LiftControllerOutputs, DeviceOutputs, DeviceReaders
from cardholder.models import MlgSettings


class EditLiftOutputForm(forms.Form):

    # reader_id = forms.ModelChoiceField(queryset = DeviceReaders.objects.filter(device_zone__range = (1, 8)).order_by('id'), widget = forms.widgets.Select(), label = "Reader No")
    reader_id = forms.ModelChoiceField(
        queryset=DeviceReaders.objects.filter(is_active=True).order_by("id"),
        widget=forms.widgets.Select(),
        label="Reader No",
    )
    output_list = forms.ModelMultipleChoiceField(
        queryset=DeviceOutputs.objects.filter(is_active=True).order_by("id"),
        widget=forms.CheckboxSelectMultiple(),
        label="Devices",
    )
    reader_no = forms.IntegerField(widget=forms.widgets.HiddenInput, required=False)

    class Meta:
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        existing_reader = kwargs.pop("existing_reader")
        super(EditLiftOutputForm, self).__init__(*args, **kwargs)
        self.fields["reader_id"].queryset = (
            DeviceReaders.objects.filter(is_active=True)
            .exclude(id__in=existing_reader)
            .order_by("id")
        )

    # def get_context_data(self, **kwargs):
    # Call the base implementation first to get the context
    # context = super(EditLiftOutputForm, self).get_context_data(**kwargs)
    # Create any data and add it to the context
    # context['some_data'] = 'This is just some data'
    # return context

    def clean(self):
        cleaned_data = super(
            EditLiftOutputForm, self
        ).clean()  # maintain validation logic in parent classes
        reader = cleaned_data.get("reader_id")
        output_list = cleaned_data.get("output_list")
        reader_no = cleaned_data.get("reader_no")
        existing_output = LiftControllerOutputs.objects.exclude(
            reader_id=reader
        ).values_list("output_id", flat=True)

        for output in output_list:
            if output.id in existing_output:
                raise forms.ValidationError("%s is assigned to other reader!" % output)
        return self.cleaned_data

    def save(self):
        # lift = super(EditLiftOutputForm, self).save(commit = False)
        reader_id = self.cleaned_data["reader_id"]
        output_list = self.cleaned_data["output_list"]
        reader_no = self.cleaned_data["reader_no"]
        mlg_output = MlgSettings.objects.filter(reader_id=reader_id)

        test_mlg = []
        for i in mlg_output:
            test_mlg.append(i)
        try:
            LiftControllerOutputs.objects.filter(reader_id=reader_id).delete()
            MlgSettings.objects.filter(reader_id=reader_id).delete()
        except:
            pass

        for output in output_list:
            LiftControllerOutputs.objects.create(
                reader_id=reader_id, output_id=output, reader_no=reader_no
            )

        # add output in mlg
        for mlg in mlg_output:
            new_output = DeviceOutputs.objects.get(
                device_zone=mlg.output_id.device_zone
            )
            if new_output in output_list:
                MlgSettings.objects.create(
                    mlg_id=mlg.mlg_id, output_id=mlg.output_id, reader_id=reader_id
                )


class LiftOutputForm(forms.Form):

    existing_reader = (
        LiftControllerOutputs.objects.values("reader_id")
        .distinct()
        .order_by("reader_id")
    )
    reader_id = forms.ModelChoiceField(
        queryset=DeviceReaders.objects.filter(is_active=True)
        .exclude(id__in=existing_reader)
        .order_by("id"),
        widget=forms.widgets.Select(),
        label="Reader No",
    )
    output_list = forms.ModelMultipleChoiceField(
        queryset=DeviceOutputs.objects.filter(is_active=True).order_by("id"),
        widget=forms.CheckboxSelectMultiple(),
        label="Devices",
    )

    class Meta:
        fields = "__all__"

    def clean(self):
        cleaned_data = super(
            LiftOutputForm, self
        ).clean()  # maintain validation logic in parent classes
        reader = cleaned_data.get("reader_id")
        output_list = cleaned_data.get("output_list")
        existing_output = LiftControllerOutputs.objects.exclude(
            reader_id=reader
        ).values_list("output_id", flat=True)
        for output in output_list:
            if output.id in existing_output:
                raise forms.ValidationError("%s is assigned to other reader!" % output)
        return self.cleaned_data

    def save(self):
        # lift = super(LiftOutputForm, self).save(commit = False)
        reader_id = self.cleaned_data["reader_id"]
        output_list = self.cleaned_data["output_list"]
        try:
            LiftControllerOutputs.objects.filter(reader_id=reader_id).delete()
        except:
            pass

        # create reader_no for new lift output assignment
        reader_no = 0
        reader_list = LiftControllerOutputs.objects.values_list("reader_no", flat=True)
        for i in range(1, 9):
            if i not in reader_list:
                reader_no = i
                break

        # reader_no = next((i for i in range(1,9) if i not in reader_list), 0)
        for output in output_list:
            LiftControllerOutputs.objects.create(
                reader_id=reader_id, output_id=output, reader_no=reader_no
            )
