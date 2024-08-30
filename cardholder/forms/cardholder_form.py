from django import forms
from django.core.exceptions import NON_FIELD_ERRORS

from datetime import datetime

from cardholder.models import Cardholder, CardholderCard, Uag, Mlg


class NewCardholderForm(forms.ModelForm):
    ch_name = forms.CharField(widget=forms.widgets.TextInput, label="Name")
    cardholder_no = forms.CharField(
        widget=forms.widgets.TextInput, label="Cardholder ID/NRIC", required=False
    )

    class Meta:
        model = Cardholder
        exclude = ["card_id"]

    def clean_cardholder_no(self):
        cardholder_no = self.cleaned_data["cardholder_no"]

        if cardholder_no:
            if len(Cardholder.objects.filter(cardholder_no=cardholder_no)) > 0:
                raise forms.ValidationError("Cardholder ID is already exist!")
        return cardholder_no


class EditCardholderForm(forms.ModelForm):
    ch_name = forms.CharField(widget=forms.widgets.TextInput, label="Name")
    cardholder_no = forms.CharField(
        widget=forms.widgets.TextInput, label="Cardholder ID/NRIC", required=False
    )
    old_no = forms.CharField(widget=forms.HiddenInput(), required=False)

    class Meta:
        model = Cardholder
        exclude = ["card_id"]

    def clean(self):
        cleaned_data = super(
            EditCardholderForm, self
        ).clean()  # maintain validation logic in parent classes
        old_no = cleaned_data.get("old_no")
        cardholder_no = cleaned_data.get("cardholder_no")

        if cardholder_no:
            if (
                len(
                    Cardholder.objects.exclude(cardholder_no=old_no).filter(
                        cardholder_no=cardholder_no
                    )
                )
                > 0
            ):
                raise forms.ValidationError("Cardholder ID is already exist!")
        return cleaned_data

    def save(self, commit=True):
        ch = super(EditCardholderForm, self).save(commit=False)
        old_no = self.cleaned_data["old_no"]
        ch_name = self.cleaned_data["ch_name"]
        cardholder_no = self.cleaned_data["cardholder_no"]
        department_id = self.cleaned_data["department_id"]
        if commit:
            if old_no:
                Cardholder.objects.filter(cardholder_no=old_no).update(
                    ch_name=ch_name,
                    cardholder_no=cardholder_no,
                    department_id=department_id,
                )
            else:
                ch.save()
        return ch


class ChCardForm(forms.ModelForm):
    csn = forms.CharField(widget=forms.widgets.TextInput, label="Card ID")
    is_access = forms.BooleanField(
        widget=forms.widgets.CheckboxInput,
        label="Access",
        initial=False,
        required=False,
    )
    is_guardtour = forms.BooleanField(
        widget=forms.CheckboxInput, label="Guard Tour", initial=False, required=False
    )
    is_engineering = forms.BooleanField(
        widget=forms.CheckboxInput, label="Engineering", initial=False, required=False
    )
    is_vip = forms.BooleanField(
        widget=forms.CheckboxInput, label="VIP", initial=False, required=False
    )
    is_management = forms.BooleanField(
        widget=forms.CheckboxInput, label="Management", initial=False, required=False
    )
    is_isolate = forms.BooleanField(
        widget=forms.CheckboxInput, label="Isolate", initial=False, required=False
    )
    is_visitor = forms.BooleanField(
        widget=forms.CheckboxInput, label="Visitor", initial=False, required=False
    )
    is_carpark = forms.BooleanField(
        widget=forms.CheckboxInput, label="Carpark", initial=False, required=False
    )
    is_handicap = forms.BooleanField(
        widget=forms.CheckboxInput, label="Handicap", initial=False, required=False
    )
    uag1 = forms.ModelChoiceField(queryset=Uag.objects.exclude(name=""), required=False)
    uag2 = forms.ModelChoiceField(queryset=Uag.objects.exclude(name=""), required=False)
    uag3 = forms.ModelChoiceField(queryset=Uag.objects.exclude(name=""), required=False)
    uag4 = forms.ModelChoiceField(queryset=Uag.objects.exclude(name=""), required=False)
    lag = forms.IntegerField(
        widget=forms.widgets.HiddenInput, required=False, initial=0
    )
    pin = forms.IntegerField(
        widget=forms.PasswordInput(render_value=True), required=False, initial=""
    )
    exp_day = forms.IntegerField(widget=forms.HiddenInput, required=False)
    exp_month = forms.IntegerField(widget=forms.HiddenInput, required=False)
    exp_year = forms.IntegerField(widget=forms.HiddenInput, required=False)
    exp_hour = forms.IntegerField(widget=forms.HiddenInput, required=False)
    exp_minute = forms.IntegerField(widget=forms.HiddenInput, required=False)
    start_day = forms.IntegerField(widget=forms.HiddenInput, required=False)
    start_month = forms.IntegerField(widget=forms.HiddenInput, required=False)
    start_year = forms.IntegerField(widget=forms.HiddenInput, required=False)
    start_hour = forms.IntegerField(widget=forms.HiddenInput, required=False)
    start_minute = forms.IntegerField(widget=forms.HiddenInput, required=False)

    class Meta:
        model = CardholderCard
        exclude = ["apb_one", "apb_two"]

    def clean(self):
        cleaned_data = super(
            ChCardForm, self
        ).clean()  # maintain validation logic in parent classes
        uag1 = cleaned_data.get("uag1")
        uag2 = cleaned_data.get("uag2")
        uag3 = cleaned_data.get("uag3")
        uag4 = cleaned_data.get("uag4")
        csn = cleaned_data.get("csn")
        exp_day = cleaned_data.get("exp_day")
        exp_month = cleaned_data.get("exp_month")
        exp_year = cleaned_data.get("exp_year")
        exp_hour = cleaned_data.get("exp_hour")
        exp_minute = cleaned_data.get("exp_minute")
        start_day = cleaned_data.get("start_day")
        start_month = cleaned_data.get("start_month")
        start_year = cleaned_data.get("start_year")
        start_hour = cleaned_data.get("start_hour")
        start_minute = cleaned_data.get("start_minute")
        if csn:
            if len(csn) < 16:
                csn = "0" * (16 - len(csn)) + csn
                cleaned_data["csn"] = csn
        if uag1:
            cleaned_data["uag1"] = Uag.objects.get(name=uag1).id
        if uag2:
            cleaned_data["uag2"] = Uag.objects.get(name=uag2).id
        if uag3:
            cleaned_data["uag3"] = Uag.objects.get(name=uag3).id
        if uag4:
            cleaned_data["uag4"] = Uag.objects.get(name=uag4).id
        if start_year and exp_year:
            if datetime(start_year, start_month, start_day, start_hour) >= datetime(
                exp_year, exp_month, exp_day, exp_hour
            ):
                raise forms.ValidationError(
                    "Start datetime must be earlier than expire datetime!"
                )
        # print(self.cleaned_data)
        return cleaned_data

    def save(self, commit=True):
        chcard = super(ChCardForm, self).save(commit=False)
        fields = self.cleaned_data
        # print(fields)
        for field in self.base_fields:
            field_data = self.cleaned_data[field]
            if field_data == None:
                fields[field] = 0
            else:
                fields[field] = field_data
        chcard.pin = fields["pin"]
        chcard.status = fields["status"]
        chcard.exp_day = fields["exp_day"]
        chcard.exp_month = fields["exp_month"]
        chcard.exp_year = fields["exp_year"]
        chcard.exp_hour = fields["exp_hour"]
        chcard.exp_minute = fields["exp_minute"]
        chcard.start_day = fields["start_day"]
        chcard.start_month = fields["start_month"]
        chcard.start_year = fields["start_year"]
        chcard.start_hour = fields["start_hour"]
        chcard.start_minute = fields["start_minute"]
        chcard.uag1 = fields["uag1"]
        chcard.uag2 = fields["uag2"]
        chcard.uag3 = fields["uag3"]
        chcard.uag4 = fields["uag4"]
        chcard.version = fields["version"]
        bit0 = int(self.cleaned_data["is_access"])
        bit1 = int(self.cleaned_data["is_guardtour"])
        bit2 = int(self.cleaned_data["is_engineering"])
        bit3 = int(self.cleaned_data["is_vip"])
        bit4 = int(self.cleaned_data["is_management"])
        bit5 = int(self.cleaned_data["is_isolate"])
        bit6 = int(self.cleaned_data["is_visitor"])
        bit7 = int(self.cleaned_data["is_carpark"])
        bit8 = int(self.cleaned_data["is_handicap"])
        function_code = int(
            str(bit8)
            + str(bit7)
            + str(bit6)
            + str(bit5)
            + str(bit4)
            + str(bit3)
            + str(bit2)
            + str(bit1)
            + str(bit0),
            2,
        )

        chcard.function_code = function_code
        chcard.csn = self.cleaned_data["csn"].upper()
        chcard.lag = fields["mlg"].id if fields["mlg"] else 0
        if commit:
            chcard.save()
        return chcard
