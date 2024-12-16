# Create your views here.
from django.shortcuts import get_object_or_404, render, redirect, HttpResponse
from .models import EventType, EventCategories
from .forms import EventTypeForm, EventCategoriesForm
from django.contrib.auth.decorators import permission_required
from os import path
from django.conf import settings
from report.audit_log import log_addition, log_change, log_deletion

# region Event Type


# Event type list page
@permission_required("general.view_eventtype", raise_exception=True)
def eventtype_index(request):
    event_type = EventType.objects.order_by("id")
    return render(request, "event_type/index.html", {"event_type": event_type})


# Add new event type
@permission_required("general.add_eventtype", raise_exception=True)
def new_eventtype(request):
    title = "Add New Event Type"
    index_temp = "event_type/index.html"
    form = EventTypeForm(request.POST or None, initial={"device_zone": 1})
    if form.is_valid():
        new_obj = form.save()
        log_addition(request, form, new_obj)
        return redirect("general:eventtype_index")
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "form.html", context)


@permission_required("general.change_eventtype", raise_exception=True)
def edit_eventtype(request, pk):
    title = "Edit Event Type"
    index_temp = "event_type/index.html"
    eventtype = get_object_or_404(EventType, pk=pk)
    old_obj = EventType.objects.get(pk=eventtype.pk)
    form = EventTypeForm(
        request.POST or None, instance=eventtype, initial={"device_zone": 1}
    )

    if form.is_valid():
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)
        return redirect("general:eventtype_index")

    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "form.html", context)


# endregion


# Security access index page
def security_index(request):
    return render(request, "security/index.html")


# region Event Categories


# Event categories list page
@permission_required("general.view_eventcategories", raise_exception=True)
def eventcat_index(request):
    title = "Event Categories"
    event_cat = EventCategories.objects.all()
    context = {
        "title": title,
        "event_cat": event_cat,
    }
    return render(request, "event_cat/index.html", context)


@permission_required("general.add_eventcategories", raise_exception=True)
def new_eventcat(request):
    title = "Add New Event Category"
    index_temp = "event_cat/index.html"
    form = EventCategoriesForm(
        request.POST or None, initial={"back_color": "#ffffff", "icon_color": "#000000"}
    )
    sound_dir = path.join(settings.MEDIA_URL, "sound_gallery\\").replace("\\", "/")
    if form.is_valid():
        new_obj = form.save()
        log_addition(request, form, new_obj)
        return redirect("general:eventcat_index")
    context = {
        "title": title,
        "index_temp": index_temp,
        "form": form,
        "sound_dir": sound_dir,
    }
    return render(request, "event_cat/event_cat_form.html", context)


@permission_required("general.change_eventcategories", raise_exception=True)
def edit_eventcat(request, pk):
    eventcat = get_object_or_404(EventCategories, pk=pk)
    title = "Edit %s" % eventcat.name
    index_temp = "event_cat/index.html"
    prop = eventcat.popup_prop
    if prop:
        form = EventCategoriesForm(
            request.POST or None,
            instance=eventcat,
            initial={
                "popup_position": prop["Position"],
                "popup_type": prop["Type"],
                "popup_close_btn": prop["CloseButton"],
                "popup_click_behaviour": prop["AddBehavior"],
                "popup_duration": int(prop["TimeOut"] / 1000),
            },
        )
    else:
        form = EventCategoriesForm(request.POST or None, instance=eventcat)
    old_obj = EventCategories.objects.get(pk=eventcat.pk)
    sound_dir = path.join(settings.MEDIA_URL, "sound_gallery\\").replace("\\", "/")
    if form.is_valid():
        # print(form.cleaned_data)
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)
        return redirect("general:eventcat_index")
    context = {
        "title": title,
        "index_temp": index_temp,
        "eventcat": eventcat,
        "form": form,
        "sound_dir": sound_dir,
    }
    return render(request, "event_cat/event_cat_form.html", context)


@permission_required("general.delete_eventcategories", raise_exception=True)
def del_eventcat(request, pk):
    eventcat = get_object_or_404(EventCategories, pk=pk)
    eventcat.delete()
    log_deletion(request, eventcat)
    return HttpResponse(status=204)


def eventcat_details(request, pk):
    eventcat = EventCategories.objects.get(pk=pk)
    title = "Event Type for %s Category" % eventcat.name
    event_type = EventType.objects.filter(event_category_id=pk)
    context = {
        "title": title,
        "event_type": event_type,
    }
    return render(request, "event_cat/event_cat_details.html", context)


# endregion
