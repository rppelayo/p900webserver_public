from django.contrib.auth import (
    login as user_login,
    authenticate,
    logout as user_logout,
    update_session_auth_hash,
)
from django.contrib.auth.decorators import permission_required, login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import Group, ContentType, Permission
from django.contrib import messages
from django.contrib.sessions.models import Session
from django.shortcuts import get_object_or_404, render, redirect, HttpResponse
from django.utils import timezone
from django.contrib.auth.signals import user_logged_in
from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import F
from django.http import JsonResponse

from monitoring.views import calc_checksum

import re
import time
import socket

from .forms import (
    NewUserForm,
    EditUserForm,
    EditSuperuserForm,
    AuthenticationForm,
    RoleForm,
    PermissionForm,
    FieldSet,
    GroupProfileForm,
    CustomPasswordChangeForm,
    EditUserCredentialSettingForm,
)
from .models import Users, Role, LoginUsers, GroupProfile
from report.audit_log import log_addition, log_change, log_deletion, login_log
from monitoring.models import Event

UDPHOST = "localhost"
UDPPORT = 50001


@permission_required("useracc.view_users", raise_exception=True)
def user_index(request):
    title = "Users"
    users = (
        Users.objects.annotate(formatted_last_login=F("last_login"))
        .values("id", "login_id", "name", "formatted_last_login", "is_active")
        .order_by("login_id")
    )

    for user in users:
        user["formatted_last_login"] = str(user["formatted_last_login"])[0:19]

    curr_user = request.user
    context = {"title": title, "users": users, "curr_user": curr_user}

    print(curr_user)
    return render(request, "user/index.html", context)


@permission_required("useracc.add_users", raise_exception=True)
def new_user(request):
    title = "Add New User"
    form = NewUserForm(request.POST or None)
    index_temp = "user/index.html"
    if form.is_valid():
        new_obj = form.save()
        log_addition(request, form, new_obj)
        return redirect("useracc:user_index")
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "form.html", context)


@permission_required("useracc.change_users", raise_exception=True)
def edit_user(request, pk):
    user = get_object_or_404(Users, pk=pk)
    title = "Edit User %s" % user
    user_role = user.groups.values_list("id", flat=True)
    is_superuser = user.is_superuser
    disabled_field = ""
    readonly_field = ""

    if is_superuser:
        disabled_field = "disabled"
        readonly_field = "readonly"

    if not user_role:
        user_role = None
    else:
        user_role = user_role[0]

    if is_superuser:
        form = EditSuperuserForm(request.POST or None, instance=user)
    else:
        form = EditUserForm(
            request.POST or None, instance=user, initial={"groups": user_role}
        )

    if form.is_valid():
        old_obj = Users.objects.get(pk=user.pk)
        new_obj = form.save(commit=False)

        password = form.cleaned_data.get("password")
        if password:
            new_obj.set_password(password)

        new_obj.save()

        if password:
            update_session_auth_hash(request, new_obj)

        log_change(request, form, old_obj, new_obj)

        return redirect("useracc:user_index")

    context = {
        "title": title,
        "form": form,
        "index_temp": "user/index.html",
        "disabled_field": disabled_field,
        "readonly_field": readonly_field,
        "is_superuser": is_superuser,
    }

    return render(request, "user/user_form.html", context)


@permission_required("useracc.delete_users", raise_exception=True)
def delete_user(request, pk):
    user = get_object_or_404(Users, pk=pk)
    user.delete()
    log_deletion(request, user)
    return redirect("useracc:user_index")


@permission_required("useracc.view_role", raise_exception=True)
def permission_index(request):
    title = "Roles"
    role = Group.objects.all()
    context = {
        "title": title,
        "role": role,
    }
    return render(request, "role_permission/index.html", context)


@permission_required("useracc.add_role", raise_exception=True)
def new_role(request):

    title = "Add New Role"
    index_temp = "role_permission/index.html"
    form = RoleForm(request.POST or None)
    group_form = GroupProfileForm(request.POST or None)
    if form.is_valid() and group_form.is_valid():
        new_obj = form.save()
        profile_obj = group_form.save(commit=False)
        profile_obj.group = new_obj
        profile_obj.save()

        log_change(request, form, None, new_obj)
        return redirect("useracc:permission_index")
    context = {
        "title": title,
        "form": form,
        "group_form": group_form,
        "index_temp": index_temp,
    }
    return render(request, "role/role_form.html", context)


@permission_required("useracc.change_role", raise_exception=True)
def edit_role(request, pk):

    role = get_object_or_404(Group, pk=pk)

    try:
        description = role.groupprofile.description
    except:
        description = ""
    title = "Edit Role %s" % role
    index_temp = "role_permission/index.html"
    form = RoleForm(request.POST or None, instance=role)
    group_form = GroupProfileForm(
        request.POST or None, initial={"description": description}
    )
    if form.is_valid() and group_form.is_valid():
        old_obj = Group.objects.get(pk=role.pk)
        new_obj = form.save()

        try:
            profile_obj = GroupProfile.objects.get(group_id=pk)
            profile_obj.description = group_form.cleaned_data["description"]
        except:
            profile_obj = group_form.save(commit=False)
            profile_obj.group = new_obj

        profile_obj.save()

        log_change(request, form, old_obj, new_obj)
        return redirect("useracc:permission_index")
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
        "group_form": group_form,
    }
    return render(request, "role/role_form.html", context)


@permission_required("useracc.delete_role", raise_exception=True)
def delete_role(request, pk):

    role = get_object_or_404(Group, pk=pk)
    role.delete()
    log_deletion(request, role)
    return redirect("useracc:permission_index")


@permission_required("useracc.view_role", raise_exception=True)
def role_permissions(request, pk):
    role = get_object_or_404(Group, pk=pk)
    title = "Manage %s Permissions" % role
    index_temp = "role_permission/index.html"
    content_type = (
        ContentType.objects.exclude(id__lte=6)
        .exclude(app_label__in=["notification"])
        .values_list("app_label", flat=True)
        .distinct("app_label")
    )
    group_perm = Group.objects.filter(id=pk).values_list("permissions", flat=True)
    initial_perm = {}
    for i in PermissionForm.Meta.fields:
        perm_id = int((re.findall("\d+", i))[0])
        if perm_id in group_perm:
            initial_perm[i] = True
    form = PermissionForm(request.POST or None, instance=role, initial=initial_perm)
    fieldset = []
    edit_modulename = {
        "setting": "Settings",
        "useracc": "User Accounts",
        "hardware": "Hardware Configuration",
        "report": "Report Generation",
    }
    for app in content_type:
        if app in list(edit_modulename.keys()):
            title = edit_modulename[str(app)]
        else:
            title = app.title()
        field = FieldSet(form, legend=app.title(), cls="cls_%s" % app, title=title)
        fieldset.append(field)
        print(fieldset)
    fieldsets = tuple(fieldset)
    print(fieldsets)
    if form.is_valid():
        form.save()
        return redirect("useracc:permission_index")
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
        "fieldsets": fieldsets,
    }
    return render(request, "role_permission/permission_form.html", context)


# region Login and Logout
def get_client_ip(request):
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    return (
        x_forwarded_for.split(",")[0]
        if x_forwarded_for
        else request.META.get("REMOTE_ADDR")
    )


def login(request):
    from hardware.views import scan_module
    from hardware.views import is_password_policy_enabled

    ip = get_client_ip(request)
    max_users = 5
    web_server_version = settings.VERSION

    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            login_id = request.POST["login_id"]
            password = request.POST["password"]
            user = authenticate(login_id=login_id, password=password)

            try:
                user_obj = Users.objects.get(login_id=login_id)
                if is_password_policy_enabled() and not user_obj.is_active:
                    return render(
                        request,
                        "user/login.html",
                        {
                            "form": form,
                            "err_msg": "Your account is locked due to too many failed login attempts.",
                        },
                    )
            except Users.DoesNotExist:
                user_obj = None

            if user is None:
                if user_obj:
                    if is_password_policy_enabled():
                        user_obj.login_retry += 1
                        limit = user_obj.login_retry_limit
                        remaining = limit - user_obj.login_retry
                        if user_obj.login_retry >= limit:
                            user_obj.is_active = False
                            user_obj.save()
                            return render(
                                request,
                                "user/login.html",
                                {
                                    "form": form,
                                    "err_msg": "Your account is locked due to too many failed login attempts.",
                                },
                            )
                        user_obj.save()
                        return render(
                            request,
                            "user/login.html",
                            {
                                "form": form,
                                "err_msg": f"The login ID or password you entered is incorrect, remaining attempts: {remaining}",
                            },
                        )
                    else:
                        return render(
                            request,
                            "user/login.html",
                            {
                                "form": form,
                                "err_msg": "The login ID or password you entered is incorrect.",
                            },
                        )
                return render(
                    request,
                    "user/login.html",
                    {
                        "form": form,
                        "err_msg": "The login ID or password you entered is incorrect.",
                    },
                )

            try:
                cleanup_expired_sessions()
                remove_existing_user_sessions(ip)

                if LoginUsers.objects.count() >= max_users:
                    return render(
                        request,
                        "user/login.html",
                        {
                            "form": form,
                            "err_msg": f"Maximum {max_users} users can login to this application!",
                        },
                    )

                if (
                    is_password_policy_enabled()
                    and user_obj
                    and user_obj.login_retry > 0
                ):
                    user_obj.login_retry = 0
                    user_obj.save()

                is_first_login = user.last_login is None

                user_login(request, user)
                add_login_event(request, user, ip)
                scan_module(request)

                if is_password_policy_enabled():
                    if user.is_password_expired():
                        messages.error(
                            request, "Your password has expired. Please change it now."
                        )
                        request.session["password_change_reason"] = "expired"
                        return redirect("useracc:change_password", pk=user.pk)

                    if user.is_password_warning_period():
                        days_left = user.days_until_password_expires()
                        messages.warning(
                            request,
                            f"Your password will expire in {days_left} days. Please consider changing it soon.",
                        )

                    if is_first_login:
                        request.session["password_change_reason"] = "first_login"
                        return redirect("useracc:change_password", pk=user.pk)

                return redirect("monitoring:dashboard_view")

            except Exception as e:
                print(f"Error during login: {e}")
                return render(
                    request,
                    "user/login.html",
                    {"form": form, "err_msg": "An error occurred."},
                )

    else:
        form = AuthenticationForm()

    return render(
        request,
        "user/login.html",
        {"form": form, "web_server_version": web_server_version},
    )


def change_password(request, pk):
    user = Users.objects.get(pk=pk)
    days_left = user.days_until_password_expires()
    print(
        f"Change password page - User {user.login_id}: Your password will expire in {days_left} days"
    )

    original_last_login = None
    is_first_login = request.user == user and user.last_login is None

    if (
        not is_first_login
        and request.session.get("password_change_reason") == "first_login"
    ):
        is_first_login = True
        original_last_login = user.last_login
        user.last_login = None
        user.save(update_fields=["last_login"])

    is_password_expired = request.user == user and days_left <= 0
    if (
        not is_password_expired
        and request.session.get("password_change_reason") == "expired"
    ):
        is_password_expired = True

    if request.method == "POST":
        form = CustomPasswordChangeForm(
            user=user, current_user=request.user, target_user=user, data=request.POST
        )
        if form.is_valid():
            form.save()

            if is_first_login:
                if original_last_login is not None:
                    user.last_login = original_last_login
                else:
                    user.last_login = timezone.now()
                user.save(update_fields=["last_login"])

            messages.success(request, "Password successfully changed.")

            storage = messages.get_messages(request)
            storage.used = True

            if "password_change_reason" in request.session:
                del request.session["password_change_reason"]

            if str(request.user.pk) == str(pk):
                logout(request)
                return redirect("useracc:login")
            else:
                return redirect("useracc:user_index")
    else:
        form = CustomPasswordChangeForm(
            user=user, current_user=request.user, target_user=user
        )

    return render(
        request,
        "user/change_password.html",
        {
            "form": form,
            "user": user,
            "is_first_login": is_first_login,
            "is_password_expired": is_password_expired,
            "change_reason": (
                "This is your first login"
                if is_first_login
                else "Your password has expired"
            ),
        },
    )


def cleanup_expired_sessions():
    sessions = Session.objects.filter(expire_date__lt=timezone.now())
    LoginUsers.objects.filter(
        session__in=sessions.values_list("session_key", flat=True)
    ).delete()
    sessions.delete()


def remove_existing_user_sessions(ip):
    ip_adds = LoginUsers.objects.filter(ip_address=ip)
    Session.objects.filter(
        session_key__in=ip_adds.values_list("session", flat=True)
    ).delete()
    ip_adds.delete()


def add_login_event(request, user, ip):
    login_log(request, "Login")
    LoginUsers.objects.create(
        ip_address=ip, login_id=user, session=request.session.session_key
    )

    try:
        latest_event_pk = Event.objects.latest("id").pk
    except ObjectDoesNotExist:
        latest_event_pk = 0

    login_event_codes = {
        "manager": 0x31,
        "user1": 0x32,
        "user2": 0x23,
        "user3": 0x25,
        "user4": 0x27,
        "user5": 0x29,
    }

    login_id = getattr(request.user, "login_id", None)
    event_code = login_event_codes.get(login_id, 0xFF)

    send_byte = [
        0x80,
        0x09,
        0x78,
        0x60,
        0x00,
        0x00,
        event_code,
    ]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    print(f"send_byte: {send_byte}")
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print("Failed to create socket")
        return HttpResponse(status=204)
    try:
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
        sock_udp.close()
        time.sleep(2)
    except:
        pass


def logout(request):
    session = request.session.session_key

    try:
        add_logout_event(request)
        LoginUsers.objects.filter(session=session).delete()
    except Exception as e:
        print(f"Error during logout: {e}")

    user_logout(request)
    return redirect("useracc:login")


def add_logout_event(request):
    login_log(request, "Logout")
    try:
        latest_event_pk = Event.objects.latest("id").pk
    except ObjectDoesNotExist:
        latest_event_pk = 0

    logout_event_codes = {
        "manager": 0x33,
        "user1": 0x34,
        "user2": 0x24,
        "user3": 0x26,
        "user4": 0x28,
        "user5": 0x2A,
    }

    login_id = getattr(request.user, "login_id", None)
    event_code = logout_event_codes.get(login_id, 0xFF)

    send_byte = [
        0x80,
        0x09,
        0x78,
        0x60,
        0x00,
        0x00,
        event_code,
    ]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    print(f"send_byte: {send_byte}")
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print("Failed to create socket")
        return HttpResponse(status=204)
    try:
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
        sock_udp.close()
        time.sleep(2)
    except Exception as e:
        print(f"Error sending UDP packet during logout: {e}")


def logout_other_devices(user, request, **kwargs):
    profile = request

    if request.session.session_key:
        LoginUsers.objects.filter(ip_address=request.ip_address).delete()

    profile.session = request.session.session_key
    profile.ip_address = request.META.get("REMOTE_ADDR")
    profile.save()


def enable_disable_user(request, pk):
    user = get_object_or_404(Users, pk=pk)

    user.is_active = not user.is_active
    if user.is_active:
        user.login_retry = 0
    user.save()

    action = "enabled" if user.is_active else "disabled"
    return JsonResponse(
        {"status": "success", "message": f"User {user.login_id} {action}"}
    )


@login_required
def user_credential_setting(request):
    if request.user.login_id != "manager":
        request.session["err_msg"] = "Only manager can access this page."
        return redirect("monitoring:dashboard_view")

    users = Users.objects.all()
    if request.method == "POST":
        form = EditUserCredentialSettingForm(users, data=request.POST)
        if form.is_valid():
            form.save()
            return render(
                request,
                "user/user_credential_setting.html",
                {
                    "form": form,
                    "users": users,
                    "success_msg": "Retry limits updated successfully.",
                },
            )
    else:
        form = EditUserCredentialSettingForm(users)

    return render(
        request, "user/user_credential_setting.html", {"form": form, "users": users}
    )
