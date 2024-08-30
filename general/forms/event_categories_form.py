from django import forms
from general.models import EventCategories
from django.conf import settings
import os

sound_files = os.listdir(
    os.path.join(settings.PROJECT_ROOT, "media\\sound_gallery\\").replace("\\", "/")
)
sound_choices = ((None, ""),) + tuple(zip(sound_files, sound_files))

position_choices = (
    ("toast-top-right", "Top Right"),
    ("toast-bottom-right", "Bottom Right"),
    ("toast-bottom-left", "Bottom Left"),
    ("toast-top-left", "Top Left"),
    ("toast-top-center", "Top Center"),
    ("toast-bottom-center", "Bottom Center"),
    ("toast-top-full-width", "Top Full Width"),
    ("toast-bottom-full-width", "Bottom Full Width"),
)

type_choices = (
    ("success", "Status"),
    ("info", "Info"),
    ("warning", "Warning"),
    ("error", "Error"),
)


class EventCategoriesForm(forms.ModelForm):

    # name = forms.CharField(widget = forms.widgets.TextInput)
    back_color = forms.CharField(widget=forms.HiddenInput(), label="Background Colour")
    icon_color = forms.CharField(widget=forms.HiddenInput(), label="Icon Colour")
    raise_alert = forms.BooleanField(
        widget=forms.widgets.CheckboxInput, label="Raised Alarm", required=False
    )
    importance_level = forms.IntegerField(
        widget=forms.HiddenInput(), label="Alarm Importance Level", required=False
    )
    icon_name = forms.CharField(
        widget=forms.HiddenInput(), label="Icon", required=False
    )
    # popup = models.BooleanField('Show Toast')
    # popup_prop = JSONField(null = True, blank = True)
    alert_sound = forms.ChoiceField(
        choices=sound_choices, widget=forms.Select(), label="Sound File", required=False
    )
    alert_sound_on = forms.BooleanField(
        widget=forms.widgets.CheckboxInput, label="Alarm Sound On", required=False
    )
    alert_sound_repeat = forms.BooleanField(
        widget=forms.widgets.CheckboxInput, label="Alarm Sound Repeat", required=False
    )
    # redirect_floorplan = models.BooleanField('Redirect to Floorplan')
    popup_position = forms.ChoiceField(
        choices=position_choices,
        widget=forms.Select(attrs={"id": "Toastr_Position"}),
        label="Position",
        required=False,
    )
    popup_type = forms.ChoiceField(
        choices=type_choices,
        widget=forms.Select(attrs={"id": "toastrType"}),
        label="Type",
        required=False,
    )
    popup_close_btn = forms.BooleanField(
        widget=forms.widgets.CheckboxInput(attrs={"id": "Toastr_CloseButton"}),
        label="Close Button",
        required=False,
    )
    popup_click_behaviour = forms.BooleanField(
        widget=forms.widgets.CheckboxInput(attrs={"id": "Toastr_AddBehavior"}),
        label="Click Behaviour",
        required=False,
    )
    popup_duration = forms.IntegerField(
        max_value=30000,
        min_value=0,
        widget=forms.widgets.NumberInput(attrs={"id": "TimeOut"}),
        label="Duration",
        required=False,
        initial=1,
    )

    class Meta:
        model = EventCategories
        exclude = [
            "priority",
            "system_categories",
            "floorplan_icon_colour1",
            "floorplan_icon_colour2",
        ]

    def save(self, commit=True):
        event_cat = super(EventCategoriesForm, self).save(commit=False)
        popup = self.cleaned_data["popup"]
        popup_prop = self.cleaned_data["popup_prop"]
        if popup:
            popup_prop = {
                "CloseButton": self.cleaned_data["popup_close_btn"],
                "AddBehavior": self.cleaned_data["popup_click_behaviour"],
                "Debug": False,
                "Type": self.cleaned_data["popup_type"],
                "Position": self.cleaned_data["popup_position"],
                "ShowDuration": 1000,
                "HideDuration": 1000,
                "TimeOut": self.cleaned_data["popup_duration"] * 1000,
                "ExtTimeOut": 1000,
            }
        event_cat.popup_prop = popup_prop
        if commit:
            event_cat.save()
        return event_cat
