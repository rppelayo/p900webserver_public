from django import forms
from cardholder.models import Mlg, MlgSettings
from hardware.models import LiftControllerOutputs, DeviceOutputs, DeviceReaders
from setting.settings import getDeviceOutputsName


class MlgForm(forms.ModelForm):
    name = forms.CharField(widget=forms.widgets.TextInput, label="Name")
    description = forms.CharField(widget=forms.widgets.TextInput, label="Description")

    class Meta:
        model = Mlg
        fields = "__all__"


class MlgSettingsForm(forms.Form):
    try:
        output = getDeviceOutputsName()
        output_list = output["output_list"]
        for output in output_list:
            locals()[output] = forms.BooleanField(required=False, label=output)
    except:
        print("Error")
    # for output in LiftControllerOutputs.objects.order_by('reader_id', 'output_id').values_list('output_id__name', flat = True):
    # for output in DeviceOutputs.objects.order_by('device_zone').values_list('name', flat = True):

    class Meta:
        fields = "__all__"

    def save(self, mlg_id):
        # print(mlg_id.__class__)
        try:
            MlgSettings.objects.filter(mlg_id=int(mlg_id)).delete()
        except:
            pass
        for field in self.base_fields:
            field_data = self.cleaned_data[field]
            if field_data == True:
                output = DeviceOutputs.objects.get(name=field)

                reader_id = LiftControllerOutputs.objects.get(
                    output_id=output.id
                ).reader_id
                # MlgSettings.objects.create(mlg_id = Mlg.objects.get(id = mlg_id), lift_output_id = LiftControllerOutputs.objects.get(output_id = output))
                MlgSettings.objects.create(
                    mlg_id=Mlg.objects.get(id=mlg_id),
                    output_id=output,
                    reader_id=reader_id,
                )
