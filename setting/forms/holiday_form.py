from django import forms
from setting.models import Holiday
from django.shortcuts import get_object_or_404


class HolidayForm(forms.ModelForm):
    holiday_datetime = forms.DateField(
        widget=forms.widgets.HiddenInput(attrs={"value": ""}), label=""
    )

    class Meta:
        model = Holiday
        fields = ["holiday_datetime", "description"]

    def save(self, commit=True):
        holiday = super(HolidayForm, self).save(commit=False)
        holiday_datetime = self.cleaned_data["holiday_datetime"]
        holiday.holiday_year = holiday_datetime.year
        holiday.holiday_month = holiday_datetime.month
        holiday.holiday_day = holiday_datetime.day
        if commit:
            holiday.save()
        return holiday

    # def get_object(self):
    # return get_object_or_404(Holiday, pk = self.request.holiday.id)
    # return Holiday.objects.get(pk = self.request.POST.get('pk'))
