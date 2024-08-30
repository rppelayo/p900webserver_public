from django import forms
from useracc.models import Role, GroupProfile
from django.contrib.auth.models import Permission, Group, ContentType
from django.forms.forms import BoundField
from setting.settings import getPermissionData

import re


class RoleForm(forms.ModelForm):
    """
    Form for adding a new role.
    """

    class Meta:
        model = Group
        # fields = ['name', 'description']
        fields = ["name"]


class GroupProfileForm(forms.ModelForm):
    # group_id = forms.CharField(widget = forms.HiddenInput(), required = False)
    class Meta:
        model = GroupProfile
        # fields = ['description', 'group_id']
        fields = ["description"]


# class PermissionForm(forms.ModelForm):
#    #permlist = [1] + list(range(3, 8))
#    can_view = forms.ModelMultipleChoiceField(queryset = Permission.objects.filter(name__contains = 'Can view').exclude(content_type_id__lte = 6), widget = forms.widgets.CheckboxSelectMultiple, required = False)
#    can_add = forms.ModelMultipleChoiceField(queryset = Permission.objects.filter(name__contains = 'Can add').exclude(content_type_id__lte = 6), widget = forms.widgets.CheckboxSelectMultiple, required = False)
#    can_change = forms.ModelMultipleChoiceField(queryset = Permission.objects.filter(name__contains = 'Can change').exclude(content_type_id__lte = 6), widget = forms.widgets.CheckboxSelectMultiple, required = False)
#    can_delete = forms.ModelMultipleChoiceField(queryset = Permission.objects.filter(name__contains = 'Can delete').exclude(content_type_id__lte = 6), widget = forms.widgets.CheckboxSelectMultiple, required = False)

#    class Meta:
#        model = Group
#        fields = ['can_view', 'can_add', 'can_change', 'can_delete']

#    def save(self, commit = True):
#        role_perm = super(PermissionForm, self).save(commit = False)
#        perms = []
#        for perm in ['can_add', 'can_change', 'can_delete', 'can_view']:
#            perm = self.cleaned_data[perm]
#            for i in range(len(perm)):
#                perms.append(perm[i].id)
#        role_perm.permissions = perms
#        if commit:
#            role_perm.save()
#        return role_perm

add = []
change = []
delete = []
view = []


class PermissionForm(forms.ModelForm):
    edit_modelname = {
        "cardholder card": "Cardholder's Card",
        "uag": "UAG",
        "uag schedule": "UAG Schedule",
        "mlg": "MLG",
        "mlg settings": "MLG Settings",
        "controller groups": "Device Group",
        "device inputs": "Input",
        "device readers": "Reader",
        "device outputs": "Output",
        "lift controller outputs": "Lift Output Assignment",
        "module config": "Modules",
        "r385config": "R385 Reader Configuration",
        "system mode": "System Datetime",
        "alarm": "Alert",
        "floor plans": "Floor Plan",
        "audit details": "Audit Report",
        "access schedules": "Schedule",
        "access schedules timings": "Schedule Timings",
        "role": "Roles & Permissions",
        "safelist": "Safe List",
    }
    all_list = getPermissionData()
    try:
        add_list = all_list["add_list"]
        view_list = all_list["view_list"]
        delete_list = all_list["delete_list"]
        change_list = all_list["change_list"]

        # for a in Permission.objects.filter(name__contains = 'Can add').values_list('id', flat = True):
        for a in add_list:
            lbl = " ".join(
                (
                    (Permission.objects.filter(id=a).get(name__contains="Can add")).name
                ).split()[2:]
            )
            # if lbl == "Cardholder's Card" or lbl == 'UAG' or lbl == 'UAG Schedule' or lbl == 'MLG Settings':
            if lbl in list(edit_modelname.keys()):
                lbl = edit_modelname[str(lbl)]
                locals()["add" + str(a)] = forms.BooleanField(required=False, label=lbl)
            else:
                locals()["add" + str(a)] = forms.BooleanField(
                    required=False, label=lbl.title()
                )
            # locals()['add' + str(a)] = forms.BooleanField(required = False, label = ' '.join(((Permission.objects.filter(id = a).get(name__contains = 'Can add')).name).split()[2:]).title())
            add.append("add%d" % a)

        # for c in Permission.objects.filter(name__contains = 'Can change').values_list('id', flat = True):
        for c in change_list:
            locals()["change" + str(c)] = forms.BooleanField(required=False, label="")
            change.append("change%d" % c)
        # for d in Permission.objects.filter(name__contains = 'Can delete').values_list('id', flat = True):
        for d in delete_list:
            locals()["delete" + str(d)] = forms.BooleanField(required=False, label="")
            delete.append("delete%d" % d)

        # for v in Permission.objects.filter(name__contains = 'Can view').values_list('id', flat = True):
        for v in view_list:
            locals()["view" + str(v)] = forms.BooleanField(required=False, label="")
            view.append("view%d" % v)

    except:
        pass

    class Meta:
        model = Group

        fields = add + change + delete + view
        # fieldsets = (
        #    ('Add', {'fields': add}),
        #    ('Change', {'fields': change})
        #    )

    def save(self, commit=True):
        role_perm = super(PermissionForm, self).save(commit=False)
        permissions = []
        # print(self.Meta.fields)
        for field in self.Meta.fields:
            field_data = self.cleaned_data[field]
            if field_data == True:
                permissions.append(int((re.findall(r"\d+", field))[0]))
                # print(field)
                # print(permissions)
        #    if perm == True:
        #        print(perm)
        role_perm.permissions = permissions
        if commit:
            role_perm.save()
        return role_perm


class FieldSet(object):
    def __init__(self, form, legend="", cls=None, title=""):
        self.form = form
        self.legend = legend
        self.cls = cls
        self.title = title

    def fields(self):
        field = []
        exclude_list = ContentType.objects.filter(
            model__in=[
                "eventtrigger",
                "securityaccess",
                "icondefinition",
                "r385function",
                "r385default",
                "floorplanicons",
                "loginusers",
                "auditlog",
                "konvafloorplans",
                "deviceinputsaction",
                "devicereadersaction",
                "groupprofile",
                "cardreader",
                "transaction",
                "destinatedreader",
            ]
        ).values_list("id", flat=True)
        # app_label = Permission.objects.filter(content_type_id__app_label = self.legend.lower()).exclude(content_type_id__in = [68, 69, 70])
        app_label = Permission.objects.filter(
            content_type_id__app_label=self.legend.lower()
        ).exclude(content_type_id__in=exclude_list)
        app_model = (
            app_label.values_list("content_type_id__model", flat=True)
            .order_by()
            .distinct("content_type_id__model")
        )

        for model in app_model:
            dict = {}
            perm = app_label.filter(content_type_id__model=model)
            add_perm = "add" + str(perm.get(name__contains="add").id)
            change_perm = "change" + str(perm.get(name__contains="change").id)
            delete_perm = "delete" + str(perm.get(name__contains="delete").id)
            view_perm = "view" + str(perm.get(name__contains="view").id)
            dict["add"] = BoundField(self.form, self.form.fields[add_perm], add_perm)
            dict["change"] = BoundField(
                self.form, self.form.fields[add_perm], change_perm
            )
            dict["delete"] = BoundField(
                self.form, self.form.fields[add_perm], delete_perm
            )
            dict["view"] = BoundField(self.form, self.form.fields[add_perm], view_perm)
            field.append(dict)
        return field
