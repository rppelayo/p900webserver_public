from django import forms
from setting.models import AccessSchedules, AccessSchedulesTimings


class NewScheduleForm(forms.ModelForm):
    name = forms.CharField(widget=forms.widgets.TextInput, label="Schedule Name")

    class Meta:
        model = AccessSchedules
        fields = "__all__"


class DelScheduleForm(forms.ModelForm):
    name = forms.CharField(widget=forms.widgets.HiddenInput)

    class Meta:
        model = AccessSchedules
        fields = "__all__"

    def save(self, commit=True):
        schedule = super(DelScheduleForm, self).save(commit=False)
        name = self.cleaned_data["name"]
        name = ""
        schedule.name = name

        if commit:
            schedule.save()
            # print('SAVE SCHEDULE')
        return schedule


class ScheduleTimingForm(forms.ModelForm):
    schedule_id = forms.IntegerField(widget=forms.widgets.HiddenInput)
    # day_of_week = forms.CharField()
    start_hr1 = forms.ChoiceField(
        choices=AccessSchedulesTimings.Hour_choices, initial=0
    )
    start_hr2 = forms.ChoiceField(
        choices=AccessSchedulesTimings.Hour_choices, initial=0
    )
    start_hr3 = forms.ChoiceField(
        choices=AccessSchedulesTimings.Hour_choices, initial=0
    )
    start_hr4 = forms.ChoiceField(
        choices=AccessSchedulesTimings.Hour_choices, initial=0
    )
    end_hr1 = forms.ChoiceField(choices=AccessSchedulesTimings.Hour_choices, initial=0)
    end_hr2 = forms.ChoiceField(choices=AccessSchedulesTimings.Hour_choices, initial=0)
    end_hr3 = forms.ChoiceField(choices=AccessSchedulesTimings.Hour_choices, initial=0)
    end_hr4 = forms.ChoiceField(choices=AccessSchedulesTimings.Hour_choices, initial=0)
    start_min1 = forms.ChoiceField(
        choices=AccessSchedulesTimings.Min_choices, initial=0
    )
    start_min2 = forms.ChoiceField(
        choices=AccessSchedulesTimings.Min_choices, initial=0
    )
    start_min3 = forms.ChoiceField(
        choices=AccessSchedulesTimings.Min_choices, initial=0
    )
    start_min4 = forms.ChoiceField(
        choices=AccessSchedulesTimings.Min_choices, initial=0
    )
    end_min1 = forms.ChoiceField(choices=AccessSchedulesTimings.Min_choices, initial=0)
    end_min2 = forms.ChoiceField(choices=AccessSchedulesTimings.Min_choices, initial=0)
    end_min3 = forms.ChoiceField(choices=AccessSchedulesTimings.Min_choices, initial=0)
    end_min4 = forms.ChoiceField(choices=AccessSchedulesTimings.Min_choices, initial=0)

    class Meta:
        model = AccessSchedulesTimings
        fields = "__all__"

    def clean(self):
        cleaned_data = super(ScheduleTimingForm, self).clean()
        sh1 = self.cleaned_data["start_hr1"]
        sh2 = self.cleaned_data["start_hr2"]
        sh3 = self.cleaned_data["start_hr3"]
        sh4 = self.cleaned_data["start_hr4"]
        eh1 = self.cleaned_data["end_hr1"]
        eh2 = self.cleaned_data["end_hr2"]
        eh3 = self.cleaned_data["end_hr3"]
        eh4 = self.cleaned_data["end_hr4"]
        sm1 = self.cleaned_data["start_min1"]
        sm2 = self.cleaned_data["start_min2"]
        sm3 = self.cleaned_data["start_min3"]
        sm4 = self.cleaned_data["start_min4"]
        em1 = self.cleaned_data["end_min1"]
        em2 = self.cleaned_data["end_min2"]
        em3 = self.cleaned_data["end_min3"]
        em4 = self.cleaned_data["end_min4"]

        # print(sh2.__class__)
        if (
            int(sh1) > int(eh1)
            or int(sh2) > int(eh2)
            or int(sh3) > int(eh3)
            or int(sh4) > int(eh4)
        ):
            raise forms.ValidationError("Start hour should be earlier than end hour!")

        if int(sh1) or int(eh1) or int(sm1) or int(em1):
            if sh1 == eh1:
                if int(sm1) >= int(em1):
                    raise forms.ValidationError(
                        "Start time {0} should be earlier than end time {0}!".format(1)
                    )

        if int(sh2) or int(eh2) or int(sm2) or int(em2):
            if sh2 == eh2:
                if int(sm2) >= int(em2):
                    raise forms.ValidationError(
                        "Start time {0} should be earlier than end time {0}!".format(2)
                    )

        if int(sh3) or int(eh3) or int(sm3) or int(em3):
            if sh3 == eh3:
                if int(sm3) >= int(em3):
                    raise forms.ValidationError(
                        "Start time {0} should be earlier than end time {0}!".format(3)
                    )

        if int(sh4) or int(eh4) or int(sm4) or int(em4):
            if sh4 == eh4:
                if int(sm4) >= int(em4):
                    raise forms.ValidationError(
                        "Start time {0} should be earlier than end time {0}!".format(4)
                    )

        return self.cleaned_data
