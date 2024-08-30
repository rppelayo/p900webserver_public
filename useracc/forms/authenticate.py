from django import forms


class AuthenticationForm(forms.Form):
    """
    Login form.
    """

    login_id = forms.CharField(
        widget=forms.widgets.TextInput(attrs={"placeholder": "Username"}),
        label="Username",
    )
    password = forms.CharField(
        widget=forms.widgets.PasswordInput(attrs={"placeholder": "Password"})
    )

    class Meta:
        fields = ["login_id", "password"]
