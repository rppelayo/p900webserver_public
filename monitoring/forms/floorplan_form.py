from django import forms
from monitoring.models import FloorPlans, KonvaFloorPlans
from hardware.models import DeviceInputs, DeviceOutputs, DeviceReaders, EventAction
from script.models import Script
from django.shortcuts import redirect
import json, os


class NewFloorplanForm(forms.ModelForm):
    name = forms.CharField(widget=forms.widgets.TextInput, label="Name")
    img_path = forms.FileField(label="File")

    class Meta:
        model = FloorPlans
        fields = ["name", "img_path"]

    def save(self, commit=True):
        floorplan = super(NewFloorplanForm, self).save(commit=False)
        img_path = self.cleaned_data["img_path"]

        try:
            old_img = FloorPlans.objects.get(id=floorplan.id)
            # print(old_img.img_path)
            if old_img.img_path != img_path:
                old_img.img_path.delete()
        except:
            pass

        if commit:
            floorplan.save()
        return floorplan


device_type_choices = (
    (None, ""),
    ("Reader", "Reader"),
    ("Input", "Input"),
    ("Output", "Output"),
)


class FloorplanDeviceForm(forms.Form):
    type = forms.ChoiceField(
        choices=device_type_choices, widget=forms.Select(), label="Device"
    )
    devicename = forms.CharField(widget=forms.HiddenInput())
    deviceid = forms.IntegerField(widget=forms.HiddenInput())
    rd = forms.ModelChoiceField(
        queryset=DeviceReaders.objects.filter(is_active=True).order_by("id"),
        widget=forms.Select(),
        required=False,
    )
    input = forms.ModelChoiceField(
        queryset=DeviceInputs.objects.filter(is_active=True).order_by("id"),
        widget=forms.Select(),
        required=False,
    )
    output = forms.ModelChoiceField(
        queryset=DeviceOutputs.objects.filter(is_active=True).order_by("id"),
        widget=forms.Select(),
        required=False,
    )
    loc_x = forms.FloatField(widget=forms.HiddenInput(), label="X", initial=0)
    loc_y = forms.FloatField(widget=forms.HiddenInput(), label="Y", initial=0)
    floorplan_id = forms.IntegerField(widget=forms.HiddenInput())

    class Meta:
        fields = "__all__"

    def clean(self):
        floorplan_id = self.cleaned_data.get("floorplan_id")
        type = self.cleaned_data.get("type")
        deviceid = self.cleaned_data.get("deviceid")
        key = type + ":" + str(deviceid)
        floorplan_devices = FloorPlans.objects.get(id=floorplan_id).coordinates[
            "nodeDataArray"
        ]
        for i in floorplan_devices:
            if i["key"] == key:
                raise forms.ValidationError("Device is already existed in floorplan!")
        return self.cleaned_data


class NewKonvaFloorplanForm(forms.ModelForm):
    name = forms.CharField(
        widget=forms.widgets.TextInput(attrs={"required": True}),
        label="Name",
        required=True,
    )
    img_path = forms.FileField(label="File")
    is_main = forms.BooleanField(label="Is Main", required=False)

    error_messages = {"duplicate_name": "Floor plan name already exists"}

    class Meta:
        model = KonvaFloorPlans
        fields = ["name", "img_path", "is_main"]

    # def clean_name(self):
    #    name = self.cleaned_data["name"]

    #    if KonvaFloorPlans.objects.filter(name = name).exists():
    #        print('Name already exists')
    #        raise forms.ValidationError(self.error_messages['duplicate_name'], code='duplicate_name')

    def save(self, commit=True):
        floorplan = super(NewKonvaFloorplanForm, self).save(commit=False)
        img_path = self.cleaned_data["img_path"]
        is_main = self.cleaned_data["is_main"]
        # name = self.cleaned_data['name']

        try:
            old_img = KonvaFloorPlans.objects.get(id=floorplan.id)
            # print(old_img.img_path)
            if old_img.img_path != img_path:
                old_img.img_path.delete()

        except:
            pass

        # update previous main floorplan
        if is_main:
            KonvaFloorPlans.objects.filter(is_main=True).update(is_main=False)

        # print('FILE PATH')
        # print(img_path.size)
        # print(img_path.size >> 20)

        if commit:
            floorplan.save()
        return floorplan


class KonvaFloorplanDeviceForm(forms.Form):
    type = forms.ChoiceField(
        choices=device_type_choices, widget=forms.Select(), label="Device"
    )
    devicename = forms.CharField(widget=forms.HiddenInput())
    deviceid = forms.IntegerField(widget=forms.HiddenInput())
    rd = forms.ModelChoiceField(
        queryset=DeviceReaders.objects.filter(is_active=True).order_by("id"),
        widget=forms.Select(),
        required=False,
    )
    input = forms.ModelChoiceField(
        queryset=DeviceInputs.objects.filter(is_active=True).order_by("id"),
        widget=forms.Select(),
        required=False,
    )
    output = forms.ModelChoiceField(
        queryset=DeviceOutputs.objects.filter(is_active=True).order_by("id"),
        widget=forms.Select(),
        required=False,
    )
    loc_x = forms.FloatField(widget=forms.HiddenInput(), label="X", initial=0)
    loc_y = forms.FloatField(widget=forms.HiddenInput(), label="Y", initial=0)
    floorplan_id = forms.IntegerField(widget=forms.HiddenInput())

    class Meta:
        fields = "__all__"

    def clean(self):
        floorplan_id = self.cleaned_data.get("floorplan_id")
        type = self.cleaned_data.get("type")
        deviceid = self.cleaned_data.get("deviceid")
        key = type + ":" + str(deviceid)
        # floorplan_devices = KonvaFloorPlans.objects.get(id = floorplan_id).coordinates["children"][0]["children"]
        # print(floorplan_devices)
        # for i in floorplan_devices:
        #    if i["attrs"]["id"] == key:
        #        raise forms.ValidationError('Device is already existed in floorplan!')
        return self.cleaned_data


class KonvaFloorplanSectorForm(forms.Form):
    floorplan_id = forms.ModelChoiceField(
        queryset=KonvaFloorPlans.objects.all().order_by("name"),
        widget=forms.Select(),
        required=False,
        label="Floor plan",
    )

    class Meta:
        fields = "__all__"

    def clean(self):
        floorplan_id = self.cleaned_data.get("floorplan_id")

        return self.cleaned_data


command_type_choices = (
    (None, ""),
    ("Floorplan", "Floorplan"),
    ("Device", "Online Control"),
    ("Action", "Event Action/ Script"),
)

reader_online_control = (
    (None, ""),
    ("ARM", "Arm"),
    ("DISARM", "Disarm"),
    ("LOCK", "Always Lock"),
    ("UNLOCK", "Always Unlock"),
    ("Access Granted", "Grant Access"),
)

input_online_control = (
    (None, ""),
    ("ARM", "Arm"),
    ("DISARM", "Disarm"),
)

output_online_control = (
    (None, ""),
    ("Activate", "Activate"),
    ("Deactivated", "Deacivate"),
)

device_type_choices2 = (
    (None, ""),
    ("reader", "Reader"),
    ("input", "Input"),
    ("output", "Output"),
)


class KonvaFloorplanCommandForm(forms.Form):
    # name = forms.CharField(widget = forms.widgets.TextInput, label = "Name")
    tooltip = forms.CharField(
        widget=forms.widgets.TextInput, label="Text", required=False
    )
    icon_name = forms.CharField(widget=forms.HiddenInput(), label="Icon")
    type = forms.ChoiceField(
        choices=command_type_choices, widget=forms.Select(), label="Type"
    )

    floorplan = forms.ModelChoiceField(
        queryset=KonvaFloorPlans.objects.all().order_by("name"),
        widget=forms.Select(),
        required=False,
    )

    device_type = forms.ChoiceField(
        choices=device_type_choices2,
        widget=forms.Select(),
        label="Device Type",
        required=False,
    )
    reader = forms.ModelChoiceField(
        queryset=DeviceReaders.objects.filter(is_active=True).order_by("id"),
        widget=forms.Select(),
        required=False,
        label="Reader",
    )
    input = forms.ModelChoiceField(
        queryset=DeviceInputs.objects.filter(is_active=True).order_by("id"),
        widget=forms.Select(),
        required=False,
        label="Input",
    )
    output = forms.ModelChoiceField(
        queryset=DeviceOutputs.objects.filter(is_active=True).order_by("id"),
        widget=forms.Select(),
        required=False,
        label="Output",
    )
    reader_ctrl = forms.ChoiceField(
        choices=reader_online_control,
        widget=forms.Select(),
        label="Online Control",
        required=False,
    )
    input_ctrl = forms.ChoiceField(
        choices=input_online_control,
        widget=forms.Select(),
        label="Online Control",
        required=False,
    )
    output_ctrl = forms.ChoiceField(
        choices=output_online_control,
        widget=forms.Select(),
        label="Online Control",
        required=False,
    )

    eventaction = forms.ModelChoiceField(
        queryset=EventAction.objects.all(),
        widget=forms.Select(),
        required=False,
        label="Event Action",
    )
    script = forms.ModelChoiceField(
        queryset=Script.objects.all(), widget=forms.Select(), required=False
    )

    # devicename = forms.CharField(widget = forms.HiddenInput())
    # deviceid = forms.IntegerField(widget = forms.HiddenInput())

    # loc_x = forms.FloatField(widget = forms.HiddenInput(), label = "X", initial = 0)
    # loc_y = forms.FloatField(widget = forms.HiddenInput(), label = "Y", initial = 0)
    # floorplan_id = forms.IntegerField(widget = forms.HiddenInput())

    class Meta:
        fields = "__all__"

    def clean(self):
        name = self.cleaned_data.get("name")
        tooltip = self.cleaned_data.get("tooltip")
        floorplan = self.cleaned_data.get("floorplan")
        type = self.cleaned_data.get("type")

        return self.cleaned_data
