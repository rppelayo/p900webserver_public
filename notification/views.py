# Create your views here.
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.decorators import permission_required
from django.forms.models import inlineformset_factory
from django.http import HttpResponse

from .forms import NotificationForm, NotificationDetailsForm
from .models import Notifications, NotificationDetails
from report.audit_log import log_addition, log_change, log_deletion


# region Notification


# Notifications index page
@permission_required("notification.view_notifications", raise_exception=True)
def notice_index(request):
    title = "Schedule Notification"
    notification = Notifications.objects.exclude(name="")
    context = {"title": title, "notification": notification}
    return render(request, "notification_index.html", context)


# Add new notification
# @permission_required('notification.add_notifications', raise_exception = True)
# def new_notification(request):
#    title = "Add New Schedule Notification"
#    form = NotificationForm(request.POST or None)
#    index_temp = "notification_index.html"
#    if form.is_valid():
#        form.save()
#        return redirect('notification:notice_index')
#    context = {
#        "title": title,
#        "form": form,
#        "index_temp": index_temp,
#    }
#    return render(request, "form.html", context)


# Add/edit notification and tasks (1 notification n's tasks)
@permission_required("notification.add_notifications", raise_exception=True)
def new_notification(request):
    title = "Manage Notification and Tasks"
    NotiFormSet = inlineformset_factory(
        Notifications, NotificationDetails, form=NotificationDetailsForm, extra=0
    )
    notification = Notifications()
    form = NotificationForm(request.POST or None, instance=notification)
    formset = NotiFormSet(request.POST or None, instance=notification)
    if "add_task" in request.POST:
        cp = request.POST.copy()
        cp["notificationdetails_set-TOTAL_FORMS"] = (
            int(cp["notificationdetails_set-TOTAL_FORMS"]) + 1
        )
        formset = NotiFormSet(cp, instance=notification)
    elif "submit" in request.POST:
        if form.is_valid():
            notification = form.save(commit=False)
            formset = NotiFormSet(request.POST or None, instance=notification)
            if formset.is_valid():
                notification.save()
                formset.save()
                log_addition(request, form, notification)
            return redirect("notification:notice_index")
    context = {
        "title": title,
        "form": form,
        "formset": formset,
    }
    return render(request, "notification_form.html", context)


@permission_required("notification.change_notifications", raise_exception=True)
def edit_notification(request, pk):
    title = "Manage Notification and Tasks"
    notification = get_object_or_404(Notifications, pk=pk)
    NotiFormSet = inlineformset_factory(
        Notifications, NotificationDetails, form=NotificationDetailsForm, extra=0
    )
    form = NotificationForm(request.POST or None, instance=notification)
    formset = NotiFormSet(request.POST or None, instance=notification)
    old_obj = Notifications.objects.get(pk=notification.id)
    if "add_task" in request.POST:
        cp = request.POST.copy()
        cp["notificationdetails_set-TOTAL_FORMS"] = (
            int(cp["notificationdetails_set-TOTAL_FORMS"]) + 1
        )
        # new_card = formset(cp, instance = cardholder)
        formset = NotiFormSet(cp, instance=notification)
    elif "submit" in request.POST:
        if form.is_valid():
            notification = form.save(commit=False)
            formset = NotiFormSet(request.POST or None, instance=notification)
            if formset.is_valid():
                notification.save()
                formset.save()
                log_change(request, form, old_obj, notification)
            return redirect("notification:notice_index")
    context = {
        "title": title,
        "form": form,
        "formset": formset,
    }
    return render(request, "notification_form.html", context)


# Delete notification
@permission_required("notification.delete_notifications", raise_exception=True)
def delete_notification(request, pk):
    notification = get_object_or_404(Notifications, pk=pk)
    notification.delete()
    log_deletion(request, notification)
    return redirect("notification:notice_index")


# Notification details settings
@permission_required("notification.view_notificationdetails", raise_exception=True)
def notification_details(request, pk):
    noti_details = NotificationDetails.objects.filter(notification_id=pk)
    noti_id = pk
    title = "%s's Details" % Notifications.objects.get(id=pk).name
    context = {
        "noti_details": noti_details,
        "title": title,
        "noti_id": noti_id,
    }
    return render(request, "notification_details.html", context)


@permission_required("notification.delete_notificationdetails", raise_exception=True)
def del_notidetails(request, pk):
    noti_details = get_object_or_404(NotificationDetails, pk=pk)
    noti_details.delete()
    log_deletion(request, noti_details)
    return HttpResponse(status=204)


# endregion
