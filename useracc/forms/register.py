from django import forms
from useracc.models import Users, Role
from django.contrib.auth.hashers import check_password
from django.contrib.auth.models import Group
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from setting.settings import pin_write, pin_read
from django.contrib.auth.forms import PasswordChangeForm as BasePasswordChangeForm
from django.db import transaction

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


class CustomPasswordChangeForm(forms.Form):
    old_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Old Password"}),
        label="Old Password",
        required=False,
    )
    new_password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "New Password"}),
        label="New Password",
    )
    new_password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Confirm New Password"}),
        label="Confirm New Password",
    )

    def __init__(self, user, current_user, target_user, *args, **kwargs):
        self.user = user
        self.current_user = current_user
        self.target_user = target_user
        super().__init__(*args, **kwargs)

        if (
            self.current_user.login_id == "manager"
            and self.current_user != self.target_user
        ):
            if "old_password" in self.fields:
                del self.fields["old_password"]
        elif self.current_user == self.target_user:
            self.fields["old_password"].required = True

    def clean_old_password(self):
        if "old_password" in self.fields:
            old_password = self.cleaned_data.get("old_password")
            if self.current_user == self.target_user:
                if not old_password:
                    raise ValidationError("Old password is required.")
                if not self.target_user.check_password(old_password):
                    raise ValidationError("Your old password is incorrect.")
            return old_password
        return None

    def clean_new_password1(self):
        from hardware.views import is_password_policy_enabled

        password = self.cleaned_data.get("new_password1", "").strip()

        if is_password_policy_enabled():
            if len(password) < 12:
                raise ValidationError("Password must be at least 12 characters long.")

            last_passwords = self.target_user.password_history.all()[:3]
            for old_password in last_passwords:
                if check_password(password, old_password.password):
                    raise ValidationError(
                        "You cannot reuse any of your last 3 passwords."
                    )

        if self.target_user.check_password(password):
            raise ValidationError(
                "Your new password cannot be the same as your current password."
            )

        return password

    def clean(self):
        cleaned_data = super().clean()
        new_password1 = cleaned_data.get("new_password1")
        new_password2 = cleaned_data.get("new_password2")

        if new_password1 and new_password2:
            new_password1 = new_password1.strip()
            new_password2 = new_password2.strip()

            if new_password1 != new_password2:
                raise ValidationError("The two new password fields must match.")

            cleaned_data["new_password1"] = new_password1
            cleaned_data["new_password2"] = new_password2

        return cleaned_data

    def save(self, commit=True):
        new_password = self.cleaned_data["new_password1"]
        if commit:
            with transaction.atomic():
                self.target_user.password_history.create(
                    password=self.target_user.password
                )
                excess_entries = self.target_user.password_history.order_by(
                    "-created_at"
                )[3:]
                for entry in excess_entries:
                    entry.delete()
                self.target_user.set_password(new_password, commit=True)
        else:
            self.target_user.set_password(new_password, commit=False)
        return self.target_user


class EditUserCredentialSettingForm(forms.Form):
    def __init__(self, users, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.users = users
        for user in users:
            self.fields[f"retry_limit_{user.id}"] = forms.IntegerField(
                label=f"Retry Limit for {user.login_id}",
                initial=user.login_retry_limit,
                min_value=1,
                max_value=20,
                widget=forms.NumberInput(
                    attrs={"class": "form-control", "style": "width: 80px;"}
                ),
            )
            self.fields[f"expiry_days_{user.id}"] = forms.IntegerField(
                label=f"Password Expiry Days for {user.login_id}",
                initial=user.password_expiry_days,
                min_value=1,
                max_value=365,
                widget=forms.NumberInput(
                    attrs={"class": "form-control", "style": "width: 80px;"}
                ),
            )
            self.fields[f"warning_days_{user.id}"] = forms.IntegerField(
                label=f"Password Warning Days for {user.login_id}",
                initial=user.password_warning_days,
                min_value=1,
                max_value=90,
                widget=forms.NumberInput(
                    attrs={"class": "form-control", "style": "width: 80px;"}
                ),
            )

    def clean(self):
        cleaned_data = super().clean()
        for user in self.users:
            retry_field = f"retry_limit_{user.id}"
            if retry_field in cleaned_data:
                limit = cleaned_data[retry_field]
                if not isinstance(limit, int) or limit < 1 or limit > 20:
                    raise ValidationError(
                        f"Retry limit for {user.login_id} must be between 1 and 20."
                    )
            expiry_field = f"expiry_days_{user.id}"
            if expiry_field in cleaned_data:
                expiry = cleaned_data[expiry_field]
                if not isinstance(expiry, int) or expiry < 1 or expiry > 365:
                    raise ValidationError(
                        f"Password expiry days for {user.login_id} must be between 1 and 365."
                    )
            warning_field = f"warning_days_{user.id}"
            if warning_field in cleaned_data:
                warning = cleaned_data[warning_field]
                if not isinstance(warning, int) or warning < 1 or warning > 90:
                    raise ValidationError(
                        f"Password warning days for {user.login_id} must be between 1 and 90."
                    )
                if warning > cleaned_data[expiry_field]:
                    raise ValidationError(
                        f"Warning days for {user.login_id} cannot exceed expiry days."
                    )
        return cleaned_data

    def save(self, commit=True):
        for user in self.users:
            retry_field = f"retry_limit_{user.id}"
            expiry_field = f"expiry_days_{user.id}"
            warning_field = f"warning_days_{user.id}"
            if retry_field in self.cleaned_data:
                user.login_retry_limit = self.cleaned_data[retry_field]
            if expiry_field in self.cleaned_data:
                user.password_expiry_days = self.cleaned_data[expiry_field]
            if warning_field in self.cleaned_data:
                user.password_warning_days = self.cleaned_data[warning_field]
            if commit:
                user.save()
        return self.users
