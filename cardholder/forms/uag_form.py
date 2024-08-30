from django import forms
from cardholder.models import Uag, UagSchedule, Department, CardholderCard
from setting.models import AccessSchedules
from django.contrib.postgres.forms import SimpleArrayField, SplitArrayField
from hardware.models import DeviceReaders
from django.db.models import Q

import re


class UagForm(forms.ModelForm):
    name = forms.CharField(widget=forms.widgets.TextInput, label="Name")
    description = forms.CharField(widget=forms.widgets.TextInput, label="Description")

    class Meta:
        model = Uag
        fields = ["name", "description"]


class DelUagForm(forms.ModelForm):
    name = forms.CharField(widget=forms.widgets.HiddenInput)
    description = forms.CharField(widget=forms.widgets.HiddenInput)

    class Meta:
        model = Uag
        fields = "__all__"

    def save(self, commit=True):
        uag = super(DelUagForm, self).save(commit=False)
        name = self.cleaned_data["name"]
        description = self.cleaned_data["description"]
        name = ""
        description = ""
        uag.name = name
        uag.description = description

        # del uag schedule
        # uagschedule = UagSchedule.objects.get(uag_id_id = uag.id)
        # zero_schedule = [0] * max(DeviceReaders.objects.values_list('device_zone', flat = True))
        # uagschedule.reader_schedule = zero_schedule

        # dep_uag = Department.objects.all()

        if commit:
            # del department uag
            # for x in dep_uag:
            # x.uags.remove(uag)

            # update cardholder uag
            # CardholderCard.objects.filter(uag1 = uag.id).update(uag1 = 0)
            # CardholderCard.objects.filter(uag2 = uag.id).update(uag2 = 0)
            # CardholderCard.objects.filter(uag3 = uag.id).update(uag3 = 0)
            # CardholderCard.objects.filter(uag4 = uag.id).update(uag4 = 0)

            # uagschedule.save()
            uag.save()

        return uag


rd_sch = []


class UagScheduleForm(forms.ModelForm):
    try:
        uag_id_id = forms.IntegerField(widget=forms.widgets.HiddenInput, label="")
        # for i in range(1, max(DeviceReaders.objects.values_list('device_zone', flat = True))+1):
        for i in range(
            1,
            max(
                DeviceReaders.objects.filter(is_active=True).values_list(
                    "device_zone", flat=True
                )
            )
            + 1,
        ):
            locals()["rd_sch" + str(i)] = forms.ModelChoiceField(
                queryset=AccessSchedules.objects.exclude(name=""),
                required=False,
                widget=forms.Select(),
                label=DeviceReaders.objects.get(device_zone=i).name,
            )
            rd_sch.append("rd_sch%d" % i)
    except:
        pass

    class Meta:
        model = UagSchedule
        fields = rd_sch + ["uag_id_id"]

    def save(self, commit=True):
        uagschedule = super(UagScheduleForm, self).save(commit=False)
        uag_id_id = self.cleaned_data["uag_id_id"]
        filtered_sch = {
            k: v for (k, v) in self.cleaned_data.items() if "rd_sch" in k and v != None
        }
        # print(filtered_sch)
        rd = []
        for k in list(filtered_sch.keys()):
            rd.append(int(re.findall(r"\d+", k)[0]))
        # print(rd)
        try:
            for i in range(1, max(rd) + 1):
                reader_schedule = [0] * max(rd)
                if i in rd:
                    for r in rd:
                        reader_schedule[r - 1] = (filtered_sch["rd_sch%d" % r]).id

            # print(reader_schedule)

            uagschedule.reader_schedule = reader_schedule
        except:
            pass

        uagschedule.uag_id_id = uag_id_id
        if commit:
            uagschedule.save()
        return uagschedule
