# Create your views here.
from datetime import datetime as dt, time

# from dateutil.parser import parse, tz
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.contrib.auth.decorators import permission_required
from django.core import serializers
from django.core.serializers import serialize
from django.core.serializers.json import DjangoJSONEncoder
from django.forms.models import inlineformset_factory, modelformset_factory
from django.forms import formset_factory, BaseModelFormSet
from django.shortcuts import get_object_or_404, render, redirect
from itertools import islice
from django.db.models import F
import collections
import json
import os

from .forms import (
    NewScheduleForm,
    NewGuidanceForm,
    HolidayForm,
    ScheduleTimingForm,
    DelScheduleForm,
)
from .models import Holiday, AccessSchedules, Guidance, AccessSchedulesTimings
from report.audit_log import (
    log_addition,
    log_change,
    log_deletion,
    backup_log,
    restore_log,
)
from .settings import settings_write, settings_read
from hardware.forms import ImportConfigurationForm
from hardware.views import (
    update_system_config_file,
    CaseSensitiveConfigParser,
    FILE_SYSTEM_CONFIG,
)

# region Holiday
HOLIDAY_FILE_NAME = "/root/p900backups/holiday.bin"
HOLIDAY_INFO_BYTES = 360


# Holiday index page
@permission_required("setting.view_holiday", raise_exception=True)
def holiday_index(request):
    return render(request, "holiday/index.html")


# Holiday json page
@permission_required("setting.view_holiday", raise_exception=True)
# def holiday_json(request):
#    holiday = Holiday.objects.all()
#    holiday_list = []
#    for holiday in holiday:
#        id = holiday.holiday_id
#        title = holiday.description
# date = holiday.holiday_datetime.strftime("%Y-%m-%dT%H:%M:%S")
#        date = holiday.holiday_datetime.strftime("%Y-%m-%d %H:%M:%S")
#        json_holiday = {'id':id, 'title':title, 'date':date}
# json_holiday = {'title':title, 'date':date}
#        holiday_list.append(json_holiday)
#    return JsonResponse(holiday_list, safe=False)


# read holiday from bin file
def holiday_json(request):
    holiday_rd = ""
    holiday_arr = []
    with open(HOLIDAY_FILE_NAME, "rb") as infile:
        holiday_rd = infile.read(os.path.getsize(HOLIDAY_FILE_NAME))

    if holiday_rd != "":
        numbers = iter(range(len(holiday_rd)))
        for i in numbers:
            day = int(holiday_rd[i])
            month = int(holiday_rd[i + 1])
            stryear = "20" + str(holiday_rd[i + 2])
            year = int(stryear)
            date = "{:4d}-{:02d}-{:02d}".format(year, month, day)

            if year >= 2000:
                # create holiday if not exists in db
                existing_date = Holiday.objects.filter(
                    holiday_year=year, holiday_month=month, holiday_day=day
                )
                if len(existing_date) == 0:
                    Holiday.objects.create(
                        holiday_day=day,
                        holiday_month=month,
                        holiday_year=year,
                        holiday_datetime=date,
                    )
                holiday_arr.append(date)

            consume(numbers, 2)

    # delete date < 2000 or not used by IBSS
    Holiday.objects.exclude(holiday_datetime__in=holiday_arr).delete()

    holiday = Holiday.objects.all()
    holiday_list = []
    for holiday in holiday:
        id = holiday.holiday_id
        title = holiday.description

        date = holiday.holiday_datetime.strftime("%Y-%m-%d %H:%M:%S")
        json_holiday = {"id": id, "title": title, "date": date}

        holiday_list.append(json_holiday)

    return JsonResponse(holiday_list, safe=False)


def consume(iterator, n):
    "Advance the iterator n-steps ahead. If n is none, consume entirely."
    # Use functions that consume iterators at C speed.
    if n is None:
        # feed the entire iterator into a zero-length deque
        collections.deque(iterator, maxlen=0)
    else:
        # advance to the empty slice starting at position n
        next(islice(iterator, n, n), None)


def holiday_sum(request):
    holiday = Holiday.objects.all().order_by("holiday_datetime")
    return render(request, "holiday/holiday_sum.html", {"holiday": holiday})


# Add new holiday in modal form
@permission_required("setting.add_holiday", raise_exception=True)
def new_holiday(request):
    form = HolidayForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            new_obj = form.save()
            save_holidaybin()
            log_addition(request, form, new_obj)
        return HttpResponse(status=204)
    context = {"form": form}
    return render(request, "holiday/holiday_form.html", context)


# Edit holiday in modal form
@permission_required("setting.change_holiday", raise_exception=True)
def edit_holiday(request, pk):
    holiday = get_object_or_404(Holiday, pk=pk)
    form = HolidayForm(request.POST or None, instance=holiday)
    if request.method == "POST":
        if "edit_event" in request.POST:
            if form.is_valid():
                old_obj = Holiday.objects.get(pk=holiday.pk)
                new_obj = form.save()
                # save_holidaybin()
                log_change(request, form, old_obj, new_obj)
            return HttpResponse(status=204)
    context = {"form": form}
    return render(request, "holiday/edit_holiday.html", context)


# Delete holiday in modal form
@permission_required("setting.delete_holiday", raise_exception=True)
def del_holiday(request, pk):
    holiday = get_object_or_404(Holiday, pk=pk)
    holiday.delete()
    save_holidaybin()
    log_deletion(request, holiday)
    return HttpResponse(status=204)


# save holiday to bin file
def save_holidaybin():
    holiday = Holiday.objects.all()
    count = int(len(holiday)) * 3
    data_wr = bytearray(HOLIDAY_INFO_BYTES)
    holiday_list = []

    for holiday in holiday:
        day = holiday.holiday_day
        month = holiday.holiday_month
        stryear = str(holiday.holiday_year)
        year = stryear[2:]

        holiday_list.append(int(day))
        holiday_list.append(int(month))
        holiday_list.append(int(year))

    for i in range(len(holiday_list)):
        try:
            data_wr[i] = int(holiday_list[i])
        except:
            data_wr[i] = 0

    try:
        with open(HOLIDAY_FILE_NAME, "wb") as outfile:
            outfile.write(data_wr)
    except IOError as e:
        print(e)

    # if (count > 0):
    # print('WRITE HOLIDAY')
    # try:
    #    with open(HOLIDAY_FILE_NAME, 'wb') as outfile:
    #        outfile.write(data_wr)
    # except IOError as e:
    #    print(e)


# endregion

# region Schedule


# Schedule index page
@permission_required("setting.view_accessschedules", raise_exception=True)
def schedule_index(request):
    title = "Schedule"
    # check: if schedule got data>0: create schedule name
    new_schedule = AccessSchedulesTimings.objects.sum_data()
    null_sch = AccessSchedules.objects.filter(name="").values_list("id", flat=True)

    for i in range(len(new_schedule)):
        if new_schedule[i] in null_sch:
            AccessSchedules.objects.filter(id=new_schedule[i]).update(
                name="Schedule " + str(new_schedule[i])
            )

    schedule = AccessSchedules.objects.exclude(name="").order_by("id")

    context = {
        "title": title,
        "schedule": schedule,
    }
    return render(request, "schedule/index.html", context)


# Add/edit schedule
# @permission_required('setting.change_accessschedules', raise_exception = True)
# def edit_schedule(request, pk = None):
#    if pk:
#        title = "Edit Schedule"
#        schedule = get_object_or_404(AccessSchedules, pk = pk)
#    else:
#        title = "New Schedule"
#        schedule = AccessSchedules.objects.filter(name = '').first()
#    form = NewScheduleForm(request.POST or None, instance = schedule)
#    index_temp = "schedule/index.html"
#    if form.is_valid():
#        old_obj = AccessSchedules.objects.get(pk=schedule.pk)
#        new_obj = form.save()
#        print(schedule.id)
#        print(schedule.id.__class__)
#        if schedule.id not in AccessSchedulesTimings.objects.values_list('schedule_id', flat = True).distinct():
#            AccessSchedulesTimings.objects.bulk_create(
#                [AccessSchedulesTimings(schedule_id = schedule.id, day_of_week = '%d' %w, start_hr1 = 0, start_min1 = 0, end_hr1 = 0, end_min1 = 0, start_hr2 = 0, start_hr3 = 0, start_hr4 = 0, start_min2 = 0, start_min3 = 0, start_min4 = 0, end_hr2 = 0, end_hr3 = 0, end_hr4 = 0, end_min2 = 0, end_min3 = 0, end_min4 = 0) for w in range(1, 9)]
#                )
#        log_change(request, form, old_obj, new_obj)
#        return redirect('setting:schedule_index')
#    context = {
#        "title": title,
#        "form": form,
#        "index_temp": index_temp,
#    }
#    return render(request, "schedule/schedule_form.html", context)


def edit_schedule(request, pk=None):
    if pk:
        title = "Edit Schedule"
        schedule = get_object_or_404(AccessSchedules, pk=pk)
        new_schedule = 0
    else:
        title = "New Schedule"
        schedule = AccessSchedules.objects.filter(name="").first()
        new_schedule = 1
    form = NewScheduleForm(request.POST or None, instance=schedule)
    index_temp = "schedule/index.html"
    if form.is_valid():
        old_obj = AccessSchedules.objects.get(pk=schedule.pk)
        new_obj = form.save()
        # print(schedule.id)
        # print(schedule.id.__class__)
        if (
            schedule.id
            not in AccessSchedulesTimings.objects.values_list(
                "schedule_id", flat=True
            ).distinct()
        ):
            AccessSchedulesTimings.objects.bulk_create(
                [
                    AccessSchedulesTimings(
                        schedule_id=schedule.id,
                        day_of_week="%d" % w,
                        start_hr1=0,
                        start_min1=0,
                        end_hr1=0,
                        end_min1=0,
                        start_hr2=0,
                        start_hr3=0,
                        start_hr4=0,
                        start_min2=0,
                        start_min3=0,
                        start_min4=0,
                        end_hr2=0,
                        end_hr3=0,
                        end_hr4=0,
                        end_min2=0,
                        end_min3=0,
                        end_min4=0,
                    )
                    for w in range(1, 9)
                ]
            )
        log_change(request, form, old_obj, new_obj)

        if new_schedule == True:
            return redirect(
                "setting:schedule_details", pk=schedule.id, flag=new_schedule
            )
        else:
            return redirect("setting:schedule_index")

    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "schedule/schedule_form.html", context)


# Delete schedule
@permission_required("setting.delete_accessschedules", raise_exception=True)
def delete_schedule(request, pk):
    schedule = get_object_or_404(AccessSchedules, pk=pk)
    timing = AccessSchedulesTimings.objects.filter(schedule_id=pk)
    title = "Delete Schedule"
    content = "Are you sure to delete %s?" % schedule.name
    form = DelScheduleForm(request.POST or None, instance=schedule)
    if form.is_valid():
        old_obj = AccessSchedules.objects.get(pk=schedule.pk)
        form.save()
        timing.delete()
        log_deletion(request, old_obj)
        return HttpResponse(status=204)
    context = {"form": form, "title": title, "content": content}
    return render(request, "schedule/delete_schedule.html", context)


def cancel_schedule(request, pk):
    print("DELETE SCHEDULE")
    schedule = get_object_or_404(AccessSchedules, pk=pk)
    timing = AccessSchedulesTimings.objects.filter(schedule_id=pk)
    timing.delete()
    schedule.name = ""
    schedule.save()

    log_deletion(request, timing)
    return redirect("setting:schedule_index")


# def schedule_details(request, pk):
#    title = "Schedule Details"
#    index_temp = "schedule/index.html"
#    schedule = get_object_or_404(AccessSchedules, pk = pk)
#    week_days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'Holiday']
#    TimingFormSet = inlineformset_factory(AccessSchedules, AccessSchedulesTimings, form = ScheduleTimingForm, extra = 8, max_num = 8)
#    #form = NewScheduleForm(request.POST or None, instance = schedule)
#    formset = TimingFormSet(request.POST or None, instance = schedule, initial = [{'day_of_week': "%d" %(i+1)} for i in range(8)])
#    #if form.is_valid():
#        #new_schedule = form.save(commit = False)
#        #formset = TimingFormSet(request.POST or None, instance = new_schedule)
#    if formset.is_valid():
#        #new_schedule.save()
#        formset.save()
#        return redirect('setting:schedule_index')
#    context = {
#        "schedule": schedule,
#        #"form": form,
#        "formset": formset,
#        "week_days": week_days,
#    }
#    return render(request, "schedule/timing_form.html", context)


# Schedule's timing setting
# @permission_required('setting.view_accessschedulestimings', raise_exception = True)
# def schedule_details(request, pk):
#    title = "Schedule Settings"
#    schedule = get_object_or_404(AccessSchedules, pk = pk)
#    schedule_id = pk
#    ScheduleFormSet = modelformset_factory(AccessSchedulesTimings, ScheduleTimingForm, formset = BaseModelFormSet, extra = 8, max_num = 8)
#    formset = ScheduleFormSet(request.POST or None, queryset = AccessSchedulesTimings.objects.filter(schedule_id = pk), initial = [{'day_of_week': "%d" %(i+1), 'schedule_id': schedule.id, } for i in range(8)])
#    if formset.is_valid():
#        formset.save()
#        log_change(request, ScheduleTimingForm, None, schedule)
#        return redirect('setting:schedule_index')
#    context = {
#        "title": title,
#        "schedule": schedule,
# "form": form,
#        "formset": formset,
#        "schedule_id": schedule_id,
#        "new_schedule": 0,
#    }
#    return render(request, "schedule/timing_form.html", context)


def schedule_details(request, pk, flag):
    # show_flag = bool(request.GET.get('flag', False))
    title = "Schedule Settings"
    schedule = get_object_or_404(AccessSchedules, pk=pk)
    schedule_id = pk
    name = schedule.name
    new_schedule = int(flag)

    ScheduleFormSet = modelformset_factory(
        AccessSchedulesTimings,
        ScheduleTimingForm,
        formset=BaseModelFormSet,
        extra=8,
        max_num=8,
    )
    formset = ScheduleFormSet(
        request.POST or None,
        queryset=AccessSchedulesTimings.objects.filter(schedule_id=pk),
        initial=[
            {
                "day_of_week": "%d" % (i + 1),
                "schedule_id": schedule.id,
            }
            for i in range(8)
        ],
    )
    # print('flag: ' + str(flag))
    if new_schedule == 1:
        schedule.name = ""
        schedule.save()
    # print('NAME1:' + str(name))
    if formset.is_valid():
        # print('NAME2:' + str(name))
        if new_schedule == 1:
            # print('SAVE')
            # print('name: ' + str(request.POST.get("schedule_name", "")))
            schedule.name = request.POST.get("schedule_name", "")
            schedule.save()

        formset.save()
        log_change(request, ScheduleTimingForm, None, schedule)
        return redirect("setting:schedule_index")

    context = {
        "title": title,
        "schedule": schedule,
        "name": name,
        # "form": form,
        "formset": formset,
        "schedule_id": schedule_id,
        "new_schedule": new_schedule,
    }
    return render(request, "schedule/timing_form.html", context)


@permission_required("setting.add_accessschedulestimings", raise_exception=True)
def timing_json(request, pk):
    timing = AccessSchedulesTimings.objects.filter(schedule_id=pk)
    timing_list = []
    for t in timing:
        if any([t.start_hr1, t.start_min1, t.end_hr1, t.end_min1]):
            timing1 = {
                "Id": 1,
                "ScheduleId": t.schedule_id,
                "DayofWeek": t.day_of_week,
                "title": "{:02d}:{:02d} - {:02d}:{:02d}".format(
                    t.start_hr1, t.start_min1, t.end_hr1, t.end_min1
                ),
                "start": "1/1/2000 "
                + time(t.start_hr1, t.start_min1).strftime("%I:%M %p"),
                "end": "1/1/2000 " + time(t.end_hr1, t.end_min1).strftime("%I:%M %p"),
            }
            timing_list.append(timing1)
        if any([t.start_hr2, t.start_min2, t.end_hr2, t.end_min2]):
            timing2 = {
                "Id": 2,
                "ScheduleId": t.schedule_id,
                "DayofWeek": t.day_of_week,
                "title": "{:02d}:{:02d} - {:02d}:{:02d}".format(
                    t.start_hr2, t.start_min2, t.end_hr2, t.end_min2
                ),
                "start": "1/1/2000 "
                + time(t.start_hr2, t.start_min2).strftime("%I:%M %p"),
                "end": "1/1/2000 " + time(t.end_hr2, t.end_min2).strftime("%I:%M %p"),
            }
            timing_list.append(timing2)
        if any([t.start_hr3, t.start_min3, t.end_hr3, t.end_min3]):
            timing3 = {
                "Id": 3,
                "ScheduleId": t.schedule_id,
                "DayofWeek": t.day_of_week,
                "title": "{:02d}:{:02d} - {:02d}:{:02d}".format(
                    t.start_hr3, t.start_min3, t.end_hr3, t.end_min3
                ),
                "start": "1/1/2000 "
                + time(t.start_hr3, t.start_min3).strftime("%I:%M %p"),
                "end": "1/1/2000 " + time(t.end_hr3, t.end_min3).strftime("%I:%M %p"),
            }
            timing_list.append(timing3)
        if any([t.start_hr4, t.start_min4, t.end_hr4, t.end_min4]):
            timing4 = {
                "Id": 4,
                "ScheduleId": t.schedule_id,
                "DayofWeek": t.day_of_week,
                "title": "{:02d}:{:02d} - {:02d}:{:02d}".format(
                    t.start_hr4, t.start_min4, t.end_hr4, t.end_min4
                ),
                "start": "1/1/2000 "
                + time(t.start_hr4, t.start_min4).strftime("%I:%M %p"),
                "end": "1/1/2000 " + time(t.end_hr4, t.end_min4).strftime("%I:%M %p"),
            }
            timing_list.append(timing4)
    return JsonResponse(timing_list, safe=False)


# @permission_required('setting.add_accessschedulestimings', raise_exception = True)
# def new_timing(request):
#    models = json.loads(request.POST.get('models'))
#    hr_val = json.loads(request.POST.get('total'))
#    print(request.POST)
#    start_t = parse(models[0]['start']).replace(tzinfo=tz.tzutc()).astimezone(tz.gettz(settings.TIME_ZONE))
#    end_t = parse(models[0]['end']).replace(tzinfo=tz.tzutc()).astimezone(tz.gettz(settings.TIME_ZONE))
#    print(str(start_t.hour) + ':' + str(start_t.minute))
#    print(str(end_t.hour) + ':' + str(end_t.minute))
#    print(start_t)
#    t = AccessSchedulesTimings.objects.get(schedule_id = models[0]['ScheduleId'], day_of_week = models[0]['DayofWeek'])
#    print(t.__dict__)
#    setattr(t, 'start_hr' + str(hr_val), start_t.hour)
#    setattr(t, 'start_min' + str(hr_val), start_t.minute)
#    setattr(t, 'end_hr' + str(hr_val), end_t.hour)
#    setattr(t, 'end_min' + str(hr_val), end_t.minute)
#    t.save()
#    return HttpResponse(status = 204)


# @permission_required('setting.change_accessschedulestimings', raise_exception = True)
# def edit_timing(request):
#    print(request.POST)
#    models = json.loads(request.POST.get('models'))
#    hr_val = models[0]['Id']
#    start_t = parse(models[0]['start']).replace(tzinfo=tz.tzutc()).astimezone(tz.gettz(settings.TIME_ZONE))
#    end_t = parse(models[0]['end']).replace(tzinfo=tz.tzutc()).astimezone(tz.gettz(settings.TIME_ZONE))
#    print(str(start_t.hour) + ':' + str(start_t.minute))
#    print(str(end_t.hour) + ':' + str(end_t.minute))
#    t = AccessSchedulesTimings.objects.get(schedule_id = models[0]['ScheduleId'], day_of_week = models[0]['DayofWeek'])
#    print(t.__dict__)
#    setattr(t, 'start_hr' + str(hr_val), start_t.hour)
#    setattr(t, 'start_min' + str(hr_val), start_t.minute)
#    setattr(t, 'end_hr' + str(hr_val), end_t.hour)
#    setattr(t, 'end_min' + str(hr_val), end_t.minute)
#    t.save()
#    return HttpResponse(status = 204)


@permission_required("setting.delete_accessschedulestimings", raise_exception=True)
def del_timing(request):
    # print(request.POST)
    print("DELETE TIMING")
    models = json.loads(request.POST.get("models"))
    hr_val = models[0]["Id"]
    t = AccessSchedulesTimings.objects.get(
        schedule_id=models[0]["ScheduleId"], day_of_week=models[0]["DayofWeek"]
    )
    print(t.__dict__)
    setattr(t, "start_hr" + str(hr_val), 0)
    setattr(t, "start_min" + str(hr_val), 0)
    setattr(t, "end_hr" + str(hr_val), 0)
    setattr(t, "end_min" + str(hr_val), 0)
    t.save()
    return HttpResponse(status=204)


# endregion


# region Guidance


# Guidance index page
@permission_required("setting.view_guidance", raise_exception=True)
def guidance_index(request):
    title = "Guidance"
    guidance = Guidance.objects.all()
    context = {"title": title, "guidance": guidance}
    return render(request, "guidance/index.html", context)


# Add new guidance
@permission_required("setting.add_guidance", raise_exception=True)
def new_guidance(request):
    title = "New Guidance"
    form = NewGuidanceForm(request.POST or None)
    index_temp = "guidance/index.html"
    if form.is_valid():
        new_obj = form.save()
        log_addition(request, form, new_obj)
        return redirect("setting:guidance_index")
    context = {"title": title, "form": form, "index_temp": index_temp}
    return render(request, "form.html", context)


# Edit guidance
@permission_required("setting.change_guidance", raise_exception=True)
def edit_guidance(request, pk):
    title = "Edit Guidance"
    guidance = get_object_or_404(Guidance, pk=pk)
    form = NewGuidanceForm(request.POST or None, instance=guidance)
    index_temp = "guidance/index.html"
    if form.is_valid():
        old_obj = Guidance.objects.get(pk=guidance.pk)
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)
        return redirect("setting:guidance_index")
    context = {"title": title, "form": form, "index_temp": index_temp}
    return render(request, "form.html", context)


# Delete guidance
@permission_required("setting.delete_guidance", raise_exception=True)
def delete_guidance(request, pk):
    guidance = get_object_or_404(Guidance, pk=pk)
    guidance.delete()
    log_deletion(request, guidance)
    return redirect("setting:guidance_index")


# endregion


# region Trigger


# Event trigger index page
def trigger_index(request):
    return render(request, "event_trigger/index.html")


# endregion


# region import export setting
def import_config(request, setting_type):
    title = "Import Configuration"
    form = ImportConfigurationForm(request.POST or None, request.FILES or None)
    print(setting_type)
    if form.is_valid():
        if setting_type == "holiday":
            handle_holiday_config(request.FILES["file"])
            return redirect("setting:holiday_index")
        elif setting_type == "schedule":
            handle_schedule_config(request.FILES["file"])
            return redirect("setting:schedule_index")

    # if request.method == 'POST':
    #    print('POST')
    #    form = form  = ImportConfigurationForm(request.POST or None, request.FILES)
    #    if form.is_valid():
    #        print('FORM VALID')
    #        if setting_type == 'holiday':
    #            handle_holiday_config(request.FILES['file'])
    #            return redirect('setting:holiday_index')
    #    print('FORM NOT VALID')
    # elif request.method == 'GET':
    #    print('GET')
    #    form = ImportConfigurationForm()
    context = {
        "title": title,
        "form": form,
        "type": setting_type,
    }
    return render(request, "import/setting_configuration_form.html", context)


def export_holiday_config(request):
    print("EXPORT HOLIDAY")
    data = {}
    setting_type = "holiday"
    data[str(setting_type)] = []
    url = ""
    try:
        # 1: create config file
        url = settings.MEDIA_ROOT + "/export_configuration/holiday_configuration.json"
        if os.path.exists(url):
            os.remove(url)
            os.mknod(url)
        else:
            os.mknod(url)

        all_holiday = Holiday.objects.all().values()

        for a in all_holiday:
            day = a["holiday_day"]
            month = a["holiday_month"]
            year = a["holiday_year"]
            a["holiday_datetime"] = "{:4d}-{:02d}-{:02d}".format(year, month, day)
            data[str(setting_type)].append(a)

        print(data)
        # 2: write config into file
        with open(url, "w") as outfile:
            json.dump(data, outfile)
        print("FILE DOWNLOADED")

    except Exception as e:
        print(e)
        pass
    backup_log(request, url, "Holiday")
    return HttpResponse(status=204)


def handle_holiday_config(file):
    error = ""
    try:
        print("IMPORT HOLIDAY")
        data = file.read().decode("utf-8")
        jsonData = json.loads(data)
        holiday = jsonData[str("holiday")]
        holiday_id = [m["holiday_id"] for m in holiday]

        if len(holiday_id) != len(set(holiday_id)):
            return HttpResponse(status=204)
        else:
            for i in holiday:
                Holiday.objects.update_or_create(
                    holiday_datetime=i["holiday_datetime"],
                    defaults={
                        "description": i["description"],
                        "holiday_day": int(i["holiday_day"]),
                        "holiday_month": int(i["holiday_month"]),
                        "holiday_year": int(i["holiday_year"]),
                    },
                )
            save_holidaybin()

    except Exception as e:
        error = e
        print(e)
        print("FILE CORRUPT")
    restore_log(request, file, "Holiday", str(error))


def export_schedule_config(request):
    print("EXPORT SCHEDULE")
    data = {}
    data["schedule"] = []
    url = ""
    try:
        # 1: create config file
        url = settings.MEDIA_ROOT + "/export_configuration/schedule_configuration.json"
        if os.path.exists(url):
            os.remove(url)
            os.mknod(url)
        else:
            os.mknod(url)

        # all_schedule = AccessSchedules.objects.all().values()
        all_schedule = AccessSchedules.objects.exclude(name="").values()

        for a in all_schedule:
            if a["name"] != "":
                a["timing"] = json.loads(
                    json.dumps(
                        list(
                            AccessSchedulesTimings.objects.filter(
                                schedule_id=a["id"]
                            ).values()
                        ),
                        cls=DjangoJSONEncoder,
                    )
                )
                # print(a['timing'])
            else:
                a["timing"] = []
            data["schedule"].append(a)

        # print(data)
        # 2: write config into file
        with open(url, "w") as outfile:
            json.dump(data, outfile)
        print("FILE DOWNLOADED")

    except Exception as e:
        print(e)
        pass

    backup_log(request, url, "Schedule")
    return HttpResponse(status=204)


def handle_schedule_config(file):
    error = ""
    try:
        print("IMPORT SCHEDULE")
        data = file.read().decode("utf-8")
        jsonData = json.loads(data)
        schedule = jsonData[str("schedule")]
        schedule_id = [m["id"] for m in schedule]

        if len(schedule_id) != len(set(schedule_id)):
            return HttpResponse(status=204)
        else:
            AccessSchedulesTimings.objects.all().delete()
            AccessSchedules.objects.all().update(name="")

            for i in schedule:
                AccessSchedules.objects.filter(id=i["id"]).update(name=i["name"])
                for x in i["timing"]:
                    AccessSchedulesTimings.objects.create(
                        id=x["id"],
                        schedule_id=i["id"],
                        day_of_week=x["day_of_week"],
                        start_hr1=x["start_hr1"],
                        start_hr2=x["start_hr2"],
                        start_hr3=x["start_hr3"],
                        start_hr4=x["start_hr4"],
                        start_min1=x["start_min1"],
                        start_min2=x["start_min2"],
                        start_min3=x["start_min3"],
                        start_min4=x["start_min4"],
                        end_hr1=x["end_hr1"],
                        end_hr2=x["end_hr2"],
                        end_hr3=x["end_hr3"],
                        end_hr4=x["end_hr4"],
                        end_min1=x["end_min1"],
                        end_min2=x["end_min2"],
                        end_min3=x["end_min3"],
                        end_min4=x["end_min4"],
                    )

    except Exception as e:
        error = e
        print(e)
        print("FILE CORRUPT")

    restore_log(request, file, "Schedule", str(error))


# endregion


@csrf_exempt
def system_index(request):
    if request.method == "POST":
        data = json.loads(request.body)
        filename = FILE_SYSTEM_CONFIG

        update_system_config_file(
            filename,
            "READER",
            "Watchdog",
            "ENABLE" if data.get("watchdog") else "DISABLE",
        )
        update_system_config_file(
            filename, "SYSTEM", "Idle_TimeHour", str(data.get("idle_time"))
        )
        update_system_config_file(
            filename,
            "SCRIPT",
            "pythonscript",
            "ENABLE" if data.get("python_scripting") else "DISABLE",
        )

        if not data.get("lift_integration"):
            update_system_config_file(filename, "LIFT", "LiftExternal", "DISABLE")
            update_system_config_file(filename, "LIFT2", "LiftMitsubishi", "DISABLE")

        update_system_config_file(
            filename,
            "EVENT",
            "PhotoEvent",
            "ENABLE" if data.get("photo_event") else "DISABLE",
        )

        return JsonResponse({"status": "success"})
    else:
        config = CaseSensitiveConfigParser()
        config.read(FILE_SYSTEM_CONFIG)
        watchdog_dict = {"ENABLE": 1, "DISABLE": 0}
        python_scripting_dict = {"ENABLE": 1, "DISABLE": 0}
        lift_external_dict = {"ENABLE": 1, "DISABLE": 0}
        lift_mitsubishi_dict = {"ENABLE": 1, "DISABLE": 0}
        photo_event_dict = {"ENABLE": 1, "DISABLE": 0}
        watchdog = watchdog_dict[config.get("READER", "Watchdog")]
        idle_time = config.get("SYSTEM", "Idle_TimeHour")
        python_scripting = python_scripting_dict[config.get("SCRIPT", "pythonscript")]
        if (
            lift_external_dict[config.get("LIFT", "LiftExternal")] == 0
            and lift_mitsubishi_dict[config.get("LIFT2", "LiftMitsubishi")] == 0
        ):
            lift_integration = 0
        else:
            lift_integration = 1
        photo_event = photo_event_dict[config.get("EVENT", "PhotoEvent")]

        context = {
            "watchdog": watchdog,
            "idle_time": idle_time,
            "python_scripting": python_scripting,
            "lift_integration": lift_integration,
            "photo_event": photo_event,
        }

        return render(request, "system/index.html", context)


@csrf_exempt
def cardholder_photo_event_index(request):
    if request.method == "POST":
        data = json.loads(request.body)
        filename = FILE_SYSTEM_CONFIG

        update_system_config_file(
            filename,
            "EVENT",
            "PhotoEvent",
            "ENABLE" if data.get("photo_event") else "DISABLE",
        )
        update_system_config_file(
            filename, "EVENT", "Reader_1_ip", f'"{data.get("reader_1_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_2_ip", f'"{data.get("reader_2_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_3_ip", f'"{data.get("reader_3_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_4_ip", f'"{data.get("reader_4_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_5_ip", f'"{data.get("reader_5_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_6_ip", f'"{data.get("reader_6_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_7_ip", f'"{data.get("reader_7_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_8_ip", f'"{data.get("reader_8_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_9_ip", f'"{data.get("reader_9_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_10_ip", f'"{data.get("reader_10_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_11_ip", f'"{data.get("reader_11_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_12_ip", f'"{data.get("reader_12_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_13_ip", f'"{data.get("reader_13_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_14_ip", f'"{data.get("reader_14_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_15_ip", f'"{data.get("reader_15_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Reader_16_ip", f'"{data.get("reader_16_ip")}"'
        )
        update_system_config_file(
            filename, "EVENT", "Remote_port", str(data.get("remote_port"))
        )
        update_system_config_file(
            filename, "EVENT", "Local_port", str(data.get("local_port"))
        )

        return JsonResponse({"status": "success"})
    else:
        config = CaseSensitiveConfigParser()
        config.read(FILE_SYSTEM_CONFIG)
        photo_event_dict = {"ENABLE": 1, "DISABLE": 0}
        photo_event = photo_event_dict[config.get("EVENT", "PhotoEvent")]
        reader_1_ip = config.get("EVENT", "Reader_1_ip")
        reader_1_ip = reader_1_ip.replace('"', "")
        reader_2_ip = config.get("EVENT", "Reader_2_ip")
        reader_2_ip = reader_2_ip.replace('"', "")
        reader_3_ip = config.get("EVENT", "Reader_3_ip")
        reader_3_ip = reader_3_ip.replace('"', "")
        reader_4_ip = config.get("EVENT", "Reader_4_ip")
        reader_4_ip = reader_4_ip.replace('"', "")
        reader_5_ip = config.get("EVENT", "Reader_5_ip")
        reader_5_ip = reader_5_ip.replace('"', "")
        reader_6_ip = config.get("EVENT", "Reader_6_ip")
        reader_6_ip = reader_6_ip.replace('"', "")
        reader_7_ip = config.get("EVENT", "Reader_7_ip")
        reader_7_ip = reader_7_ip.replace('"', "")
        reader_8_ip = config.get("EVENT", "Reader_8_ip")
        reader_8_ip = reader_8_ip.replace('"', "")
        reader_9_ip = config.get("EVENT", "Reader_9_ip")
        reader_9_ip = reader_9_ip.replace('"', "")
        reader_10_ip = config.get("EVENT", "Reader_10_ip")
        reader_10_ip = reader_10_ip.replace('"', "")
        reader_11_ip = config.get("EVENT", "Reader_11_ip")
        reader_11_ip = reader_11_ip.replace('"', "")
        reader_12_ip = config.get("EVENT", "Reader_12_ip")
        reader_12_ip = reader_12_ip.replace('"', "")
        reader_13_ip = config.get("EVENT", "Reader_13_ip")
        reader_13_ip = reader_13_ip.replace('"', "")
        reader_14_ip = config.get("EVENT", "Reader_14_ip")
        reader_14_ip = reader_14_ip.replace('"', "")
        reader_15_ip = config.get("EVENT", "Reader_15_ip")
        reader_15_ip = reader_15_ip.replace('"', "")
        reader_16_ip = config.get("EVENT", "Reader_16_ip")
        reader_16_ip = reader_16_ip.replace('"', "")
        remote_port = config.get("EVENT", "Remote_port")
        local_port = config.get("EVENT", "Local_port")

        context = {
            "photo_event": photo_event,
            "reader_1_ip": reader_1_ip,
            "reader_2_ip": reader_2_ip,
            "reader_3_ip": reader_3_ip,
            "reader_4_ip": reader_4_ip,
            "reader_5_ip": reader_5_ip,
            "reader_6_ip": reader_6_ip,
            "reader_7_ip": reader_7_ip,
            "reader_8_ip": reader_8_ip,
            "reader_9_ip": reader_9_ip,
            "reader_10_ip": reader_10_ip,
            "reader_11_ip": reader_11_ip,
            "reader_12_ip": reader_12_ip,
            "reader_13_ip": reader_13_ip,
            "reader_14_ip": reader_14_ip,
            "reader_15_ip": reader_15_ip,
            "reader_16_ip": reader_16_ip,
            "remote_port": remote_port,
            "local_port": local_port,
        }

        return render(request, "cardholder_photo_event/index.html", context)


@csrf_exempt
def lift_integration_index(request):
    if request.method == "POST":
        data = json.loads(request.body)
        filename = FILE_SYSTEM_CONFIG
        if data.get("lift_integration") == "disable_lift":
            update_system_config_file(filename, "LIFT", "LiftExternal", "DISABLE")
            update_system_config_file(filename, "LIFT2", "LiftMitsubishi", "DISABLE")
        elif data.get("lift_integration") == "hitachi_lift":
            update_system_config_file(filename, "LIFT", "LiftExternal", "ENABLE")
            update_system_config_file(filename, "LIFT2", "LiftMitsubishi", "DISABLE")
        elif data.get("lift_integration") == "mitsubishi_lift":
            update_system_config_file(filename, "LIFT", "LiftExternal", "DISABLE")
            update_system_config_file(filename, "LIFT2", "LiftMitsubishi", "ENABLE")

        update_system_config_file(
            filename, "LIFT", "TranslatorIP", f'"{data.get("translator_ip")}"'
        )
        update_system_config_file(
            filename, "LIFT", "TranslatorPORT", str(data.get("translator_port"))
        )
        update_system_config_file(
            filename, "LIFT", "MicroPcIP", f'"{data.get("micro_pc_ip")}"'
        )
        update_system_config_file(
            filename, "LIFT", "MicroPcPORT", str(data.get("micro_pc_port"))
        )
        update_system_config_file(
            filename, "LIFT", "LocalPORT", str(data.get("local_port"))
        )

        update_system_config_file(
            filename, "LIFT2", "ElsgwIP", f'"{data.get("elsgw_ip")}"'
        )
        update_system_config_file(
            filename, "LIFT2", "ElsgwPORT", str(data.get("elsgw_port"))
        )
        update_system_config_file(
            filename, "LIFT2", "AcsPORT", str(data.get("acs_port"))
        )
        update_system_config_file(
            filename, "LIFT2", "ElsgwDeviceNumber", str(data.get("elsgw_device_number"))
        )
        update_system_config_file(
            filename, "LIFT2", "AcsDeviceNumber", str(data.get("acs_device_number"))
        )
        update_system_config_file(
            filename, "LIFT2", "BoardingFloor", str(data.get("boarding_floor"))
        )
        update_system_config_file(
            filename,
            "LIFT2",
            "NonstopOperation",
            "1" if data.get("non_stop_operation") else "0",
        )

        return JsonResponse({"status": "success"})
    else:
        config = CaseSensitiveConfigParser()
        config.read(FILE_SYSTEM_CONFIG)
        lift_external_dict = {"ENABLE": 1, "DISABLE": 0}
        lift_mitsubishi_dict = {"ENABLE": 1, "DISABLE": 0}
        if (
            lift_external_dict[config.get("LIFT", "LiftExternal")] == 0
            and lift_mitsubishi_dict[config.get("LIFT2", "LiftMitsubishi")] == 0
        ):
            lift_integration = "disable_lift"
        elif (
            lift_external_dict[config.get("LIFT", "LiftExternal")] == 1
            and lift_mitsubishi_dict[config.get("LIFT2", "LiftMitsubishi")] == 0
        ):
            lift_integration = "hitachi_lift"
        elif (
            lift_external_dict[config.get("LIFT", "LiftExternal")] == 0
            and lift_mitsubishi_dict[config.get("LIFT2", "LiftMitsubishi")] == 1
        ):
            lift_integration = "mitsubishi_lift"
        translator_ip = config.get("LIFT", "TranslatorIP")
        translator_ip = translator_ip.replace('"', "")
        translator_port = config.get("LIFT", "TranslatorPORT")
        micro_pc_ip = config.get("LIFT", "MicroPcIP")
        micro_pc_ip = micro_pc_ip.replace('"', "")
        micro_pc_port = config.get("LIFT", "MicroPcPORT")
        local_port = config.get("LIFT", "LocalPORT")

        elsgw_ip = config.get("LIFT2", "ElsgwIP")
        elsgw_ip = elsgw_ip.replace('"', "")
        elsgw_port = config.get("LIFT2", "ElsgwPORT")
        acs_port = config.get("LIFT2", "AcsPORT")
        elsgw_device_number = config.get("LIFT2", "ElsgwDeviceNumber")
        acs_device_number = config.get("LIFT2", "AcsDeviceNumber")
        boarding_floor = config.get("LIFT2", "BoardingFloor")
        non_stop_operation = config.get("LIFT2", "NonstopOperation")

        context = {
            "lift_integration": lift_integration,
            "translator_ip": translator_ip,
            "translator_port": translator_port,
            "micro_pc_ip": micro_pc_ip,
            "micro_pc_port": micro_pc_port,
            "local_port": local_port,
            "elsgw_ip": elsgw_ip,
            "elsgw_port": elsgw_port,
            "acs_port": acs_port,
            "elsgw_device_number": elsgw_device_number,
            "acs_device_number": acs_device_number,
            "boarding_floor": boarding_floor,
            "non_stop_operation": non_stop_operation,
        }

        return render(request, "lift_integration/index.html", context)
