from django import forms
from useracc.models import Users, Role
from django.contrib.auth.models import Group
from django.core.validators import MinValueValidator
from setting.settings import pin_write, pin_read
from django.contrib.auth.forms import PasswordChangeForm as BasePasswordChangeForm

# from useracc.views import NAVIKEYPIN_FILE_NAME, NAVIKEYPIN_INFO_BYTES
# from useracc.views import getNavikeyPin

NAVIKEYPIN_FILE_NAME = "navikeypin.bin"
NAVIKEYPIN_INFO_BYTES = 6


class NewUserForm(forms.ModelForm):
    """
    Form for adding a new user.
    """

    login_id = forms.CharField(widget=forms.widgets.TextInput, label="Login ID")
    name = forms.CharField(
        widget=forms.widgets.TextInput, label="User Name", required=False
    )
    # role = forms.ModelChoiceField(queryset = Role.objects.all(), widget = forms.Select(), label = "Role")
    groups = forms.ModelChoiceField(
        queryset=Group.objects.all(), widget=forms.Select(), label="Role"
    )
    password1 = forms.CharField(widget=forms.widgets.PasswordInput, label="Password")
    password2 = forms.CharField(
        widget=forms.widgets.PasswordInput, label="Confirm Password"
    )
    # idletime_logout = forms.IntegerField(label = "Auto Logout (Idle)", help_text = "Setting in minutes. Set to 0 to prevent auto logout")
    idletime_logout = forms.IntegerField(
        label="Auto Logout (Idle)",
        initial=5,
        min_value=1,
        help_text="Setting in minutes",
    )

    class Meta:
        model = Users
        fields = [
            "login_id",
            "name",
            "groups",
            "password1",
            "password2",
            "idletime_logout",
        ]

    def clean(self):
        """
        Verify that the values entered into the password fields match.
        """
        cleaned_data = super(NewUserForm, self).clean()

        if "password1" in self.cleaned_data and "password2" in self.cleaned_data:
            if self.cleaned_data["password1"] != self.cleaned_data["password2"]:
                raise forms.ValidationError(
                    "Passwords don't match. Please enter the correct password again."
                )
        return self.cleaned_data

    def save(self, commit=True):
        user = super(NewUserForm, self).save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        group = self.cleaned_data["groups"]
        if commit:
            user.save()
            user.groups = [group]
        return user


class EditUserForm(forms.ModelForm):

    # login_id = forms.CharField(widget = forms.widgets.TextInput(attrs={'disabled': True}), label = "Login ID")
    login_id = forms.CharField(widget=forms.widgets.TextInput, label="Login ID")
    name = forms.CharField(
        widget=forms.widgets.TextInput, label="User Name", required=False
    )
    groups = forms.ModelChoiceField(
        queryset=Group.objects.all(), widget=forms.Select(), label="Role"
    )
    # idletime_logout = forms.IntegerField(label = "Auto Logout (Idle)", help_text = "Setting in minutes. Set to 0 to prevent auto logout")
    idletime_logout = forms.IntegerField(
        label="Auto Logout (Idle)",
        initial=5,
        min_value=1,
        help_text="Setting in minutes",
    )
    navikey_pin = forms.IntegerField(
        widget=forms.PasswordInput(render_value=True), required=False
    )

    class Meta(NewUserForm.Meta):
        exclude = ["password1", "password2"]

    def save(self, commit=True):
        user = super(EditUserForm, self).save(commit=False)
        group = self.cleaned_data["groups"]

        # save navikey pin number
        pin = self.cleaned_data["navikey_pin"]
        # strpin = str(pin)
        # data_wr = bytearray(len(strpin))

        # for i in range(len(strpin)):
        #   try:
        #       data_wr[i] = int(strpin[i])
        #   except:
        #       data_wr[i] = 0

        if commit:
            # if (len(strpin) > 3 and pin != None ):
            if pin != None:
                # print('WRITE PIN')
                # print(pin)
                # with open('/root/settings/navikeypin.bin', 'wb') as outfile:
                with open("/root/settings/navikeypin.bin", "w") as outfile:
                    # outfile.write(data_wr)
                    outfile.write(pin)
            user.save()
            user.groups = [group]
        return user


class EditSuperuserForm(forms.ModelForm):

    # login_id = forms.CharField(widget = forms.widgets.TextInput(attrs={'disabled': True}), label = "Login ID")
    login_id = forms.CharField(widget=forms.widgets.TextInput, label="Login ID")
    name = forms.CharField(
        widget=forms.widgets.TextInput, label="Username", required=False
    )
    password1 = forms.CharField(
        widget=forms.widgets.PasswordInput(attrs={"placeholder": "Password"}),
        label="Password",
    )
    password2 = forms.CharField(
        widget=forms.widgets.PasswordInput(attrs={"placeholder": "Password"}),
        label="Confirm Password",
    )
    # groups = forms.ModelChoiceField(queryset = Group.objects.all(), widget = forms.Select(), label = "Role")
    # idletime_logout = forms.IntegerField(label = "Auto Logout (Idle)", help_text = "Setting in minutes. Set to 0 to prevent auto logout")
    idletime_logout = forms.IntegerField(
        label="Auto Logout (Idle)",
        initial=5,
        min_value=1,
        help_text="Setting in minutes",
        required=False,
    )
    # navikey_pin = forms.IntegerField(widget = forms.PasswordInput(render_value = True), required = False)

    class Meta(NewUserForm.Meta):
        # exclude = ['password1', 'password2', 'groups']
        exclude = ["groups"]

    def clean(self):
        """
        Verify that the values entered into the password fields match.
        """
        cleaned_data = super(EditSuperuserForm, self).clean()

        if "password1" in self.cleaned_data and "password2" in self.cleaned_data:
            if self.cleaned_data["password1"] != self.cleaned_data["password2"]:
                raise forms.ValidationError(
                    "Passwords don't match. Please enter the correct password again."
                )
        return self.cleaned_data

    def save(self, commit=True):
        user = super(EditSuperuserForm, self).save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        # group = self.cleaned_data['groups']

        # save navikey pin number
        # pin = self.cleaned_data['navikey_pin']
        # strpin = str(pin)
        # data_wr = bytearray(len(strpin))

        # for i in range(len(strpin)):
        #   try:
        #       data_wr[i] = int(strpin[i])
        #   except:
        #       data_wr[i] = 0

        if commit:
            # if (len(strpin) > 3 and pin != None ):
            # if (pin != None ):
            # print('WRITE PIN')
            # print(pin)
            #    with open('/root/settings/navikeypin.bin', 'w') as outfile:
            # outfile.write(data_wr)
            #        outfile.write(str(pin))
            user.save()
            # user.groups = [group]
        return user


class CustomPasswordChangeForm(BasePasswordChangeForm):
    """
    Custom Password Change Form to hide the old password field when the current user
    is changing someone else's password.
    """

    def __init__(self, *args, **kwargs):
        current_user = kwargs.pop("current_user", None)
        target_user = kwargs.pop("target_user", None)
        super().__init__(*args, **kwargs)

        # Hide old password if current_user is not the same as target_user
        if current_user and target_user and current_user != target_user:
            self.fields.pop("old_password")

    def clean_old_password(self):
        # Only validate the old password if the field is present (i.e. for own password change)
        if "old_password" in self.cleaned_data:
            return super().clean_old_password()
        return None  # Skip validation if the field is not present
