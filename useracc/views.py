# Create your views here.
from django.contrib.auth import login as user_login, authenticate, logout as user_logout, update_session_auth_hash
from django.contrib.auth.decorators import permission_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import Group, ContentType, Permission
from django.contrib import messages
from django.contrib.sessions.models import Session
from django.shortcuts import get_object_or_404, render, redirect, HttpResponse
from django.utils import timezone
from django.contrib.auth.signals import user_logged_in
from django.conf import settings

import re

from .forms import NewUserForm, EditUserForm, EditSuperuserForm, AuthenticationForm, RoleForm, PermissionForm, FieldSet, GroupProfileForm
from .models import Users, Role, LoginUsers, GroupProfile
from report.audit_log import log_addition, log_change, log_deletion, login_log

#region User

# User index page
@permission_required('useracc.view_users', raise_exception = True)
def user_index(request):
    title = "Users"
    users = Users.objects.order_by('login_id')
    curr_user = request.user
    context = {
        "title": title,
        "users": users,
        "curr_user": curr_user
    }
    
    print(curr_user)
    return render(request, "user/index.html", context)


# Add new user
@permission_required('useracc.add_users', raise_exception = True)
def new_user(request):
    """
    Add new user view
    """
    title = "Add New User"
    form = NewUserForm(request.POST or None)
    index_temp = "user/index.html"
    if form.is_valid():
        new_obj = form.save()
        log_addition(request, form, new_obj)
        return redirect('useracc:user_index')
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "form.html", context)


# Edit user info without editing password
@permission_required('useracc.change_users', raise_exception = True)
def edit_user(request, pk):
    """
    Edit user view
    """
    user = get_object_or_404(Users, pk = pk)
    title = "Edit User %s" %user
    user_role = Users.objects.get(id = pk).groups.values_list('id', flat = True)
    is_superuser = user.is_superuser
    disabled_field = ""
    readonly_field = ""
    if is_superuser == True:
        disabled_field = "disabled"
        readonly_field = "readonly"
    
    if not user_role:
        user_role = None
    else:
        user_role = user_role[0]
        
    #read navikey:
    pin_rd = '' 
    #with open('/root/settings/navikeypin.bin', 'rb') as infile:
    with open('/root/settings/navikeypin.bin', 'r') as infile:
        pin_rd = infile.read(6)

    navikey_pin = ''
    if(pin_rd != ""):
        #for x in pin_rd:
        #    navikey_pin += str(x)
        navikey_pin = str(pin_rd)
    else:
        print("length of data_rd =", 0)
    
    #form = EditUserForm(request.POST or None, instance = user, initial = {'groups': user_role, 'navikey_pin': navikey_pin})
    if is_superuser == True:
        form = EditSuperuserForm(request.POST or None, instance = user)
    else:
        form = EditUserForm(request.POST or None, instance = user, initial = {'groups': user_role})
    index_temp = "user/index.html"
    
    if form.is_valid():
        old_obj = Users.objects.get(pk=user.pk)
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)
        return redirect('useracc:user_index')
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
        "disabled_field": disabled_field,
        "readonly_field": readonly_field,
        "is_superuser": is_superuser,
    }
    return render(request, "user/user_form.html", context)


# Delete user
@permission_required('useracc.delete_users', raise_exception = True)
def delete_user(request, pk):
    user = get_object_or_404(Users, pk = pk)
    user.delete()
    log_deletion(request, user)
    return redirect('useracc:user_index')


# Edit user's password
#@permission_required('useracc.change_users', raise_exception = True)
def edit_pw(request, pk):
    title = "Change Password"
    act_url = "/users/edit_password/" + pk
    user = get_object_or_404(Users, pk = pk)
    if request.method == 'POST':
        form = PasswordChangeForm(user = user, data = request.POST)
        if form.is_valid():
            #print(form.user)
            form.save()
            update_session_auth_hash(request, form.user)
            log_change(request, form, None, user)
            return redirect('useracc:user_index')
        else:
            return HttpResponse(status = 204)
    else:
        form = PasswordChangeForm(user = user)
    context = {
        "form": form,
        "title": title,
        "act_url": act_url
    }
    return render(request, "modal_form.html", context)

#endregion


#region Roles and Permissions

# Roles index page
@permission_required('useracc.view_role', raise_exception = True)
def permission_index(request):
    title = "Roles"
    #role = Role.objects.all()
    role = Group.objects.all()
    context = {
        "title": title,
        "role": role,
    }
    return render(request, "role_permission/index.html", context)


# Add new role
@permission_required('useracc.add_role', raise_exception = True)
def new_role(request):
    """
    Add new role view
    """
    title = "Add New Role"
    index_temp = "role_permission/index.html"
    form = RoleForm(request.POST or None)
    group_form = GroupProfileForm(request.POST or None)
    if form.is_valid() and group_form.is_valid():
        new_obj = form.save()
        profile_obj = group_form.save(commit = False)
        profile_obj.group = new_obj
        profile_obj.save()
        
        log_change(request, form, None, new_obj)
        return redirect('useracc:permission_index')
    context = {
        'title': title,
        'form': form,
        'group_form': group_form,
        "index_temp": index_temp,
    }
    return render(request, "role/role_form.html", context)


# Edit role
@permission_required('useracc.change_role', raise_exception = True)
def edit_role(request, pk):
    """
    Edit role view
    """
    #role = get_object_or_404(Role, pk = pk)
    role = get_object_or_404(Group, pk = pk)
    #groupprofile = get_object_or_404(GroupProfile, group_id = pk)
    
    try:
        description = role.groupprofile.description
    except:
        description = ''
    title = "Edit Role %s" %role
    index_temp = "role_permission/index.html"
    form = RoleForm(request.POST or None, instance = role)
    group_form = GroupProfileForm(request.POST or None, initial = {'description': description} )
    #group_form = GroupProfileForm(request.POST or None, initial = groupprofile )
    if form.is_valid() and group_form.is_valid():
        old_obj = Group.objects.get(pk=role.pk)
        new_obj = form.save()
        
        try:
            profile_obj = GroupProfile.objects.get(group_id = pk)
            profile_obj.description = group_form.cleaned_data['description']
        except:
            profile_obj = group_form.save(commit = False)
            profile_obj.group = new_obj
        
        profile_obj.save()
        
        log_change(request, form, old_obj, new_obj)
        return redirect('useracc:permission_index')
    context = {
        'title': title,
        'form': form,
        "index_temp": index_temp,
        'group_form': group_form,
    }
    return render(request, "role/role_form.html", context)


# Delete role
@permission_required('useracc.delete_role', raise_exception = True)
def delete_role(request, pk):
    #role = get_object_or_404(Role, pk = pk)
    role = get_object_or_404(Group, pk = pk)
    role.delete()
    log_deletion(request, role)
    return redirect('useracc:permission_index')


# Role's permissions settings
@permission_required('useracc.view_role', raise_exception = True)
def role_permissions(request, pk):
    #role = get_object_or_404(Role, pk = pk)
    role = get_object_or_404(Group, pk = pk)
    title = "Manage %s Permissions" %role
    index_temp = "role_permission/index.html"
    content_type = ContentType.objects.exclude(id__lte = 6).exclude(app_label__in = ['notification'] ).values_list('app_label', flat = True).distinct('app_label')
    group_perm = Group.objects.filter(id = pk).values_list('permissions', flat = True)
    initial_perm = {}
    for i in PermissionForm.Meta.fields:
        perm_id = int((re.findall('\d+', i))[0])
        if perm_id in group_perm:
            initial_perm[i] = True
    form = PermissionForm(request.POST or None, instance = role, initial = initial_perm)
    fieldset = []
    edit_modulename = {"setting": "Settings", "useracc": "User Accounts", "hardware": "Hardware Configuration", "report": "Report Generation"}
    for app in content_type:
        if app in list(edit_modulename.keys()):
            title = edit_modulename[str(app)]
        else:
            title = app.title() 
        field = FieldSet(form, legend = app.title(), cls = "cls_%s" %app, title = title)
        #field = FieldSet(form, legend = title, cls = "cls_%s" %app)
        fieldset.append(field)
        print(fieldset)
    fieldsets = tuple(fieldset)
    print(fieldsets)
    if form.is_valid():
        #TO_DO: Record audit log
        form.save()
        return redirect('useracc:permission_index')
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
        "fieldsets": fieldsets,
    }
    return render(request, "role_permission/permission_form.html", context)

#endregion


#region Login and Logout

# User login page
def login(request):
    """
    Login view
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    max_users = 5
    web_server_version = settings.VERSION
    if request.method == 'POST':
        form = AuthenticationForm(data = request.POST)
        if form.is_valid:
            try:
                sessions = Session.objects.filter(expire_date__lt = timezone.now())
                LoginUsers.objects.filter(session__in = sessions.values_list('session_key', flat = True)).delete()
                sessions.delete()
                
                #if ip address already exists, delete previous session
                ip_adds = LoginUsers.objects.filter(ip_address = ip)
                Session.objects.filter(session_key__in = ip_adds.values_list('session', flat = True)).delete()
                ip_adds.delete()
               
            except:
                pass
            
            
            if len(LoginUsers.objects.all()) >= max_users:
                return render(request, "user/login.html", {'form': form,
                                                           'err_msg': 'There are only maximum %s users can login to this application!' %max_users})
            else:
                user = authenticate(login_id = request.POST['login_id'], password = request.POST['password'])
                if user is not None:
                    user_login(request, user)
                    #print(request.session.session_key)
                    login_log(request, "Login")
                    LoginUsers.objects.create(ip_address = ip, login_id = request.user, session = request.session.session_key)
                    return redirect('monitoring:dashboard_view')
                else:
                    return render(request, "user/login.html", {'form': form, 'err_msg': 'The login ID or password you entered is incorrect.'})
    
    else:
        form = AuthenticationForm()
    
    ##check for each login member..if
    return render(request, "user/login.html", {'form': form, 'web_server_version': web_server_version})


# User logout page
def logout(request):
    """
    Logout view
    """
    
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    session = request.session.session_key
    login_log(request, "Logout")
    user_logout(request)
    try:
        LoginUsers.objects.get(session = session).delete()
    except:
        pass
    
    return redirect('useracc:login')

def logout_other_devices(user, request, **kwargs):
    """
    Delete session(logout all) other devices with same credential.
    """
    #ori
    #profile = user.useraccount
    #profile = get_object_or_404(LoginUsers, login_id = user)
    profile = request
    
    #if profile.session:
        #LoginUsers.objects.filter(session = profile.session).delete()
        
	
    if request.session.session_key:
	    LoginUsers.objects.filter(ip_address = request.ip_address).delete()
    
    profile.session = request.session.session_key
    profile.ip_address = request.META.get('REMOTE_ADDR')
    profile.save()

#user_logged_in.connect(logout_other_devices)

#endregion