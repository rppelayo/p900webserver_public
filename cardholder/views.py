# Create your views here.
from django.contrib.auth.decorators import permission_required
from django.core.validators import ValidationError
from django.db import IntegrityError
from django.db.models import Q
from django.forms.forms import BoundField
from django.forms.models import (
    inlineformset_factory,
    BaseInlineFormSet,
    modelformset_factory,
)
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render, redirect

# from django.forms.formsets import formset_factory
from django.conf import settings

from os import system
from .forms import (
    UagForm,
    DepartmentForm,
    MlgForm,
    MlgSettingsForm,
    NewCardholderForm,
    EditCardholderForm,
    ChCardForm,
    UagScheduleForm,
    DelUagForm,
)
from .models import (
    Uag,
    Department,
    Mlg,
    MlgSettings,
    Cardholder,
    CardholderCard,
    UagSchedule,
)
from hardware.models import LiftControllerOutputs, DeviceReaders, DeviceOutputs
from monitoring.templatetags import event_tags
from monitoring.views import calc_checksum
from report.audit_log import (
    log_addition,
    log_change,
    log_deletion,
    schedule_log,
    backup_log,
    restore_log,
)
from setting.models import AccessSchedules
from setting.settings import settings_write, settings_read
from hardware.forms import ImportConfigurationForm

from psycopg2._json import json

import os
import time
import socket

UDPHOST = "localhost"
UDPPORT = 50001

LIFTGROUP_FILE_NAME = "/root/p900backups/liftgroup.bin"
LIFTGROUP_MAX_SUM = 256
LIFTGROUP_INFO_BYTES = 176
LIFTGROUPNAME_FILE_NAME = "/root/p900backups/liftgroupName.bin"
LIFTGROUPNAME_INFO_BYTES = 32
LIFTASSIGNMENT_FILE_NAME = "/root/p900backups/liftReaderOutputAssignment.bin"
LIFTASSIGNMENT_INFO_BYTES = 176 + 8

# region Cardholder

# region Carholder index page

# @permission_required('cardholder.view_cardholder', raise_exception = True)
# def cardholder_index(request):
#    title = "Cardholders"
#    #card = CardholderCard.objects.all().order_by('ch__ch_name')
#    card = CardholderCard.objects.all().order_by('-id')
#    context = {
#        'title': title,
#        'card': card,
#    }
#    return render(request, "cardholder/index.html", context)


@permission_required("cardholder.view_cardholder", raise_exception=True)
def cardholder_index(request):
    title = "Cardholders"
    context = {
        "title": title,
    }
    return render(request, "cardholder/index.html", context)


@permission_required("cardholder.view_cardholder", raise_exception=True)
def ch_json(request):
    # (request.GET)
    iDisplayLength = int(request.GET.get("iDisplayLength"))
    iDisplayStart = int(request.GET.get("iDisplayStart"))
    column_filter = request.GET.get("column_filter")
    # iTotalRecords = str(Cardholder.objects.distinct('ch_name', 'cardholder_no').count())
    iTotalRecords = str(Cardholder.objects.count())
    column_dict = {
        "0": "ch_name",
        "1": "cardholder_no",
        "2": "department_id",
        "3": "card_id",
    }
    if column_filter:
        if column_filter == "2":
            department_list = Department.objects.filter(
                name__icontains=request.GET.get("sSearch_2")
            ).values_list("id", flat=True)
            filtered_cardholder = Cardholder.objects.filter(
                department_id__in=department_list
            )
        elif column_filter == "3":
            card_list = CardholderCard.objects.filter(
                csn__icontains=request.GET.get("sSearch_3")
            ).values_list("id", flat=True)
            filtered_cardholder = Cardholder.objects.filter(card_id__in=card_list)
        else:
            kwargs = {
                "{0}__icontains".format(column_dict[column_filter]): request.GET.get(
                    "sSearch_" + column_filter
                )
            }
            filtered_cardholder = Cardholder.objects.filter(**kwargs)
        # filtered_cardholder = Cardholder.objects.filter(Q(ch_name__contains = sSearch)|Q(cardholder_no__contains = sSearch)).order_by('id')
        cardholder = filtered_cardholder[iDisplayStart : iDisplayStart + iDisplayLength]
        iTotalDisplayRecords = str(filtered_cardholder.count())
    else:
        # cardholder = Cardholder.objects.distinct('ch_name', 'cardholder_no')[iDisplayStart:iDisplayStart+iDisplayLength]
        cardholder = Cardholder.objects.order_by("id")[
            iDisplayStart : iDisplayStart + iDisplayLength
        ]
        iTotalDisplayRecords = iTotalRecords
    ch_data = {
        "sEcho": request.GET.get("sEcho"),
        "iTotalRecords": iTotalRecords,
        "iTotalDisplayRecords": iTotalDisplayRecords,
    }
    # print(iTotalDisplayRecords)
    ch_list = []
    for c in cardholder:
        id = c.id
        ch_name = c.ch_name
        cardholder_no = c.cardholder_no
        try:
            card_id = CardholderCard.objects.get(id=c.card_id).csn
        except:
            card_id = None
        try:
            department = Department.objects.get(id=c.department_id_id).name
        except:
            department = None
        json_cardholder = {
            "id": id,
            "ch_name": ch_name,
            "cardholder_no": cardholder_no,
            "card_id": card_id,
            "department": department,
        }
        ch_list.append(json_cardholder)
    ch_data["aaData"] = ch_list
    return JsonResponse(ch_data, safe=False)


# endregion

# region Cardholder settings


@permission_required("cardholder.add_cardholder", raise_exception=True)
def new_cardholder(request):
    title = "New Cardholder"
    action = "new"
    form = NewCardholderForm(request.POST or None)
    context = {
        "title": title,
        "form": form,
        "action": action,
    }
    if request.method == "POST":
        if form.is_valid():
            new_ch = form.save()
            log_addition(request, NewCardholderForm, new_ch)
            return JsonResponse(new_ch.id, safe=False)
        else:
            return JsonResponse({"field_err": form.errors}, safe=False)
    return render(request, "cardholder/ch_form2.html", context)


@permission_required("cardholder.change_cardholder", raise_exception=True)
def edit_cardholder(request, pk):
    cardholder = get_object_or_404(Cardholder, pk=pk)
    title = "Edit Cardholder {0}".format(cardholder.ch_name)
    action = "edit"
    form = EditCardholderForm(
        request.POST or None,
        instance=cardholder,
        initial={"old_no": cardholder.cardholder_no},
    )
    if request.method == "POST":
        if form.is_valid():
            old_obj = Cardholder.objects.get(pk=cardholder.pk)
            new_obj = form.save()
            log_change(request, form, old_obj, new_obj)
            return JsonResponse(new_obj.cardholder_no, safe=False)
        else:
            return JsonResponse({"field_err": form.errors}, safe=False)
    context = {
        "title": title,
        "form": form,
        "action": action,
    }
    return render(request, "cardholder/ch_form2.html", context)


@permission_required("cardholder.delete_cardholder", raise_exception=True)
def del_ch(request, pk):
    ch = get_object_or_404(Cardholder, pk=pk)
    chs = Cardholder.objects.filter(cardholder_no=ch.cardholder_no)
    card = CardholderCard.objects.filter(
        id__in=list(chs.values_list("card_id", flat=True))
    )
    chs.delete()
    card.delete()
    log_deletion(request, ch)
    return JsonResponse("cardholder", safe=False)


# region unused code

# Add new cardholder and card (1 cardholder 1 card only)
# @permission_required('cardholder.add_cardholder', raise_exception = True)
# def new_cardholder(request):
#    title = "Manage Cardholder and Card"
#    CardholderFormSet = inlineformset_factory(CardholderCard, Cardholder, form = CardholderForm, extra = 1, max_num = 1, min_num = 1, validate_min = True)
#    form = ChCardForm(request.POST or None, initial = {'status':1, 'is_access':True})
#    formset = CardholderFormSet(request.POST or None)
#    context = {
#        "title": title,
#        "form": form,
#        "formset": formset
#    }
#    if form.is_valid():
#        card = form.save(commit = False)
#        #print(card)
#        formset = CardholderFormSet(request.POST or None, instance = card)
#        log_addition(request, form, card)
#        if formset.is_valid():
#            try:
#                card.save()
#            except IntegrityError:
#                context.update({'error_msg': 'Card ID already existed!'})
#                return render(request, "cardholder/ch_form.html", context)
#            new_ch = formset.save()
#            log_addition(request, CardholderForm, new_ch)
#            return redirect('cardholder:cardholder_index')
#    return render(request, "cardholder/ch_form.html", context)


# Edit cardholder and card
# @permission_required('cardholder.change_cardholder', raise_exception = True)
# def edit_cardholder(request):
#    title = "Manage Cardholder and Card"
#    card = get_object_or_404(CardholderCard, pk = pk)
#    fc = list('{0:09b}'.format(card.function_code))
#    #csn = event_tags.int_to_hex(card.csn)
#    csn = card.csn
#    form = ChCardForm(request.POST or None, instance = card, initial = {'csn':csn, 'is_access':bool(int(fc[8])), 'is_guardtour':bool(int(fc[7])), 'is_engineering':bool(int(fc[6])), 'is_vip':bool(int(fc[5])), 'is_management':bool(int(fc[4])), 'is_isolate':bool(int(fc[3])), 'is_visitor':bool(int(fc[2])), 'is_carpark':bool(int(fc[1])), 'is_handicap':bool(int(fc[0]))})
#    CardholderFormSet = inlineformset_factory(CardholderCard, Cardholder, form = CardholderForm, extra = 1, max_num = 1, min_num = 1, validate_min = True)
#    formset = CardholderFormSet(request.POST or None, instance = card)
#    context = {
#        "title": title,
#        "form": form,
#        "formset": formset
#    }
#    if form.is_valid():
#        old_card = CardholderCard.objects.get(pk=card.pk)
#        card = form.save(commit = False)
#        formset = CardholderFormSet(request.POST or None, instance = card)
#        log_change(request, form, old_card, card)
#        if formset.is_valid():
#            old_ch = Cardholder.objects.get(card_id=card.id)
#            try:
#                card.save()
#            except IntegrityError:
#                context.update({'error_msg': 'Card ID already existed!'})
#                return render(request, "cardholder/ch_form.html", context)
#            new_ch = formset.save()
#            log_change(request, CardholderForm(request.POST, instance = old_ch), old_ch, Cardholder.objects.get(card_id=pk))
#            return redirect('cardholder:cardholder_index')
#    return render(request, "cardholder/ch_form.html", context)


# Add/edit cardholder and card (1 cardholder n's cards)
# def new_cardholder(request, pk = None):
#    title = "Manage Cardholder and Card"
#    if pk:
#        cardholder = get_object_or_404(Cardholder, pk = pk)
#    else:
#        cardholder = Cardholder()
#    CardFormSet = inlineformset_factory(Cardholder, CardholderCard, form = ChCardForm, extra = 0)
#    form = CardholderForm(request.POST or None, instance = cardholder)
#    formset = CardFormSet(request.POST or None, instance = cardholder)
#    if 'add_card' in request.POST:
#        cp = request.POST.copy()
#        cp['cardholdercard_set-TOTAL_FORMS'] = int(cp['cardholdercard_set-TOTAL_FORMS'])+ 1
#        #new_card = formset(cp, instance = cardholder)
#        formset = CardFormSet(cp, instance = cardholder)
#    elif 'submit' in request.POST:
#        if form.is_valid():
#            cardholder = form.save(commit=False)
#            formset = CardFormSet(request.POST or None, instance = cardholder)
#            if formset.is_valid():
#                cardholder.save()
#                formset.save()
#            return redirect('cardholder:cardholder_index')
#    context = {
#        "title": title,
#        "form": form,
#        "formset": formset
#    }
#    return render(request, "cardholder/ch_form.html", context)


# Delete cardholder and card
# @permission_required('cardholder.delete_cardholder', raise_exception = True)
# def del_ch(request, pk):
#    card = get_object_or_404(CardholderCard, pk = pk)
#    card.delete()
#    log_deletion(request, card)
#    return redirect('cardholder:cardholder_index')

# endregion

# endregion

# region Card settings


@permission_required("cardholder.view_cardholdercard", raise_exception=True)
def card_sum(request, pk):
    cardholder = get_object_or_404(Cardholder, pk=pk)
    title = cardholder.ch_name
    card_ids = Cardholder.objects.filter(
        ch_name=cardholder.ch_name, cardholder_no=cardholder.cardholder_no
    ).values_list("card_id", flat=True)
    cards = CardholderCard.objects.filter(id__in=card_ids)
    context = {
        "title": title,
        "cards": cards,
        "cardholder_id": pk,
    }
    return render(request, "cardholder/card_sum.html", context)


@permission_required("cardholder.add_cardholdercard", raise_exception=True)
def new_card(request, pk):
    cardholder = get_object_or_404(Cardholder, pk=pk)
    title = "{0}'s New Card".format(cardholder.ch_name)
    initial_data = {"status": 1, "is_access": True, "version": ""}
    if cardholder.department_id:
        x = 0
        for i in cardholder.department_id.uags.all():
            x += 1
            initial_data["uag" + str(x)] = i.id
    form = ChCardForm(request.POST or None, initial=initial_data)
    context = {
        "title": title,
        "form": form,
    }
    try:
        if form.is_valid():
            card = form.save()
            if cardholder.card_id:
                Cardholder.objects.create(
                    ch_name=cardholder.ch_name,
                    cardholder_no=cardholder.cardholder_no,
                    department_id=cardholder.department_id,
                    card_id=card.id,
                )
            else:
                cardholder.card_id = card.id
            cardholder.save()
            log_addition(request, form, card)
            return redirect("cardholder:cardholder_index")
    except:
        context.update({"err_msg": "Form error!"})
        return render(request, "cardholder/card_form.html", context)
    return render(request, "cardholder/card_form.html", context)


# @permission_required('cardholder.change_cardholdercard', raise_exception = True)
def edit_card(request, pk):
    card = get_object_or_404(CardholderCard, pk=pk)
    title = "Edit {0}'s Card".format(Cardholder.objects.get(card_id=int(pk)).ch_name)
    fc = list("{0:09b}".format(card.function_code))
    pin = card.pin if card.pin else ""
    version = card.version if card.version else ""
    form = ChCardForm(
        request.POST or None,
        instance=card,
        initial={
            "pin": pin,
            "version": version,
            "is_access": bool(int(fc[8])),
            "is_guardtour": bool(int(fc[7])),
            "is_engineering": bool(int(fc[6])),
            "is_vip": bool(int(fc[5])),
            "is_management": bool(int(fc[4])),
            "is_isolate": bool(int(fc[3])),
            "is_visitor": bool(int(fc[2])),
            "is_carpark": bool(int(fc[1])),
            "is_handicap": bool(int(fc[0])),
        },
    )
    context = {
        "title": title,
        "form": form,
    }
    try:
        if form.is_valid():
            old_card = CardholderCard.objects.get(pk=card.pk)
            card = form.save()
            log_change(request, form, old_card, card)
            return redirect("cardholder:cardholder_index")
    except:
        context.update({"err_msg": "Form error!"})
        return render(request, "cardholder/card_form.html", context)
    return render(request, "cardholder/card_form.html", context)


@permission_required("cardholder.delete_cardholdercard", raise_exception=True)
def del_card(request, pk):
    card = get_object_or_404(CardholderCard, pk=pk)
    ch = get_object_or_404(Cardholder, card_id=card.id)
    card.delete()
    ch.delete()
    log_deletion(request, card)
    return JsonResponse("card", safe=False)


# endregion

# endregion


# region User Access Group


# Uag index page
@permission_required("cardholder.view_uag", raise_exception=True)
def uag_index(request):

    title = "User Access Group"
    # check: if uag got data>0: create uag name
    new_uag = UagSchedule.objects.sum_data()
    null_sch = Uag.objects.filter(name="").values_list("id", flat=True)

    for i in new_uag:
        if i in null_sch:
            Uag.objects.filter(id=i).update(
                name="UAG " + str(i), description="UAG " + str(i)
            )

    uag = Uag.objects.exclude(name="").order_by("id")
    null_uag = Uag.objects.filter(name="").first()

    context = {"title": title, "uag": uag, "null_uag": null_uag}
    return render(request, "uag/index.html", context)


# Add/edit uag
@permission_required("cardholder.add_uag", raise_exception=True)
def edit_uag(request, pk):
    uag = get_object_or_404(Uag, pk=pk)
    if uag.name == "":
        title = "New User Access Group"
        new_uag = 1
    else:
        title = "Edit User Access Group"
        new_uag = 0
    form = UagForm(request.POST or None, instance=uag)
    index_temp = "uag/index.html"
    if form.is_valid():
        old_obj = Uag.objects.get(pk=uag.pk)
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)

        if new_uag == 1:
            return redirect("cardholder:uag_schedule", pk=uag.id, flag=new_uag)
        else:
            return redirect("cardholder:uag_index")

    context = {"title": title, "form": form, "index_temp": index_temp}
    return render(request, "schedule/schedule_form.html", context)


# Delete uag
@permission_required("cardholder.delete_uag", raise_exception=True)
# def delete_uag(request, pk):

#    uag = get_object_or_404(Uag, pk = pk)
#    title = "Delete User Access Group"
# content = "Are you sure to delete %s?" %uag.name
#    content = "Are you sure you want to delete this UAG? This UAG will be removed from the affected cardholder(s) and Department(s)."
#    form = DelUagForm(request.POST or None, instance = uag)
#    if form.is_valid():
#        old_obj = Uag.objects.get(pk=uag.pk)

# del uag schedule
#        uagschedule = UagSchedule.objects.get(uag_id_id = uag.id)
#        zero_schedule = [0] * max(DeviceReaders.objects.values_list('device_zone', flat = True))
#        uagschedule.reader_schedule = zero_schedule
#        uagschedule.save()
#        form.save()

# del department uag
#        dep_uag = Department.objects.all()
#        for x in dep_uag:
#            x.uags.remove(uag)

# update cardholder uag
#        CardholderCard.objects.filter(uag1 = uag.id).update(uag1 = 0)
#        CardholderCard.objects.filter(uag2 = uag.id).update(uag2 = 0)
#        CardholderCard.objects.filter(uag3 = uag.id).update(uag3 = 0)
#        CardholderCard.objects.filter(uag4 = uag.id).update(uag4 = 0)


# uag.refresh_from_db()
#        log_deletion(request, old_obj)
#        return HttpResponse(status = 204)
#    context = {
#        'form': form,
#        'title': title,
#        'content': content
#    }

#    return render(request, "schedule/delete_schedule.html", context)


def delete_uag(request, pk):
    uag = get_object_or_404(Uag, pk=pk)

    # clear uag name
    uag.name = ""
    uag.description = ""
    uag.save()

    # clear uag schedule
    uagschedule = UagSchedule.objects.get(uag_id_id=uag.id)
    zero_schedule = [0] * max(
        DeviceReaders.objects.values_list("device_zone", flat=True)
    )
    uagschedule.reader_schedule = zero_schedule
    uagschedule.save()

    # del department uag
    dep_uag = Department.objects.all()
    for x in dep_uag:
        x.uags.remove(uag)

    # update cardholder uag
    CardholderCard.objects.filter(uag1=uag.id).update(uag1=0)
    CardholderCard.objects.filter(uag2=uag.id).update(uag2=0)
    CardholderCard.objects.filter(uag3=uag.id).update(uag3=0)
    CardholderCard.objects.filter(uag4=uag.id).update(uag4=0)

    log_deletion(request, uag)
    return redirect("cardholder:uag_index")


# Uag's reader schedule settings
# @permission_required('cardholder.view_uagschedule', raise_exception = True)
# def uag_schedule(request, pk):
def uag_schedule(request, pk, flag):
    new_uag = int(flag)
    rd_sch = {"uag_id_id": pk}
    uag = get_object_or_404(Uag, pk=pk)
    if int(pk) in UagSchedule.objects.values_list("uag_id_id", flat=True):
        uag_sch = get_object_or_404(UagSchedule, uag_id_id=pk)
        sch = UagSchedule.objects.get(uag_id_id=pk).reader_schedule
        for i in sch:
            if i != 0:
                for x in (x for x, y in enumerate(sch) if y == i):
                    # print(x+1)
                    rd_sch["rd_sch%d" % (x + 1)] = i
        # print(rd_sch)
        form = UagScheduleForm(request.POST or None, instance=uag_sch, initial=rd_sch)
        old_obj = UagSchedule.objects.get(uag_id=pk)
    else:
        # print(rd_sch)
        form = UagScheduleForm(request.POST or None, initial=rd_sch)
        old_obj = None
    # print(old_obj)
    title = "%s Schedule Settings" % uag
    if form.is_valid():
        new_obj = form.save()
        schedule_log(request, form, old_obj, new_obj)
        return redirect("cardholder:uag_index")
    context = {"title": title, "uag": uag, "form": form, "new_uag": new_uag}
    return render(request, "uag/uagschedule_form.html", context)


# endregion


# region Multi Lift Access Group


@permission_required("cardholder.view_mlg", raise_exception=True)
def mlg_index(request):
    reader_ids = loa_read_bin()
    mlg_read_bin(reader_ids)

    title = "Multi Lift Access Group"
    mlg = Mlg.objects.all()
    lift_output = LiftControllerOutputs.objects.all().order_by("reader_no")
    total_reader = LiftControllerOutputs.objects.values("reader_id").distinct().count()

    context = {
        "title": title,
        "mlg": mlg,
        "lift_output": lift_output,
        "total_reader": total_reader,
    }
    return render(request, "mlg/index.html", context)


# get Lift Output Assignments
def loa_read_bin():
    reader = []
    reader_id = [0 for x in range(8)]
    if os.path.isfile(LIFTASSIGNMENT_FILE_NAME) == False:
        print("loa_read(): " + LIFTASSIGNMENT_FILE_NAME + " is not exist.")
        return False

    loa = settings_read(LIFTASSIGNMENT_FILE_NAME, 0, LIFTASSIGNMENT_INFO_BYTES)
    MlgSettings.objects.all().delete()
    LiftControllerOutputs.objects.all().delete()

    if loa != "":
        for x in range(8):
            readers = [
                access_bit(loa[x * 22 : (x * 22) + 22], i) for i in range(22 * 8)
            ]
            reader_id[x] = int(loa[x + 176])
            for r in range(len(readers)):
                if readers[r] == 1 and reader_id[x] > 0:
                    LiftControllerOutputs.objects.create(
                        reader_id=DeviceReaders.objects.get(device_zone=reader_id[x]),
                        output_id=DeviceOutputs.objects.get(device_zone=r + 1),
                        reader_no=x + 1,
                    )
    return reader_id


# get group from bin file
def mlg_read_bin(reader_id):
    mlg_list = []
    mlg_name_list = []
    reader_list = LiftControllerOutputs.objects.values_list("reader_id").distinct()

    # create file if not exists
    if os.path.isfile(LIFTGROUP_FILE_NAME) == False:
        f = open(LIFTGROUP_FILE_NAME, "wb")
        f.close()
    if os.path.isfile(LIFTGROUPNAME_FILE_NAME) == False:
        f = open(LIFTGROUPNAME_FILE_NAME, "wb")
        f.close()

    if os.path.isfile(LIFTGROUP_FILE_NAME) == False:
        print("mlg_read(): " + LIFTGROUP_FILE_NAME + " is not exist.")
        return False

    with open(LIFTGROUP_FILE_NAME, "rb") as fd:
        for i in range(LIFTGROUP_MAX_SUM):
            fd.seek(LIFTGROUP_INFO_BYTES * i, 0)
            buff = fd.read(LIFTGROUP_INFO_BYTES)
            mlg_list.append(buff)

    if mlg_list != "":
        i = 1
        for mlg in mlg_list:
            total_data = sum(mlg[a] for a in range(len(mlg)))
            if total_data > 0:
                # get name
                name = "MLG " + str(i)
                data_rd = settings_read(
                    LIFTGROUPNAME_FILE_NAME, i - 1, LIFTGROUPNAME_INFO_BYTES
                )
                if len(data_rd) == 0:
                    print("no name")
                elif data_rd[0] == "\0":
                    print("no name")
                else:
                    name = str(data_rd, encoding="utf-8").split("\0")[0]
                # print(str(i) + ': ' + str(name))

                try:
                    mlg_obj = Mlg.objects.get(id=i)
                except:
                    mlg_obj = Mlg(
                        id=i, name="MLG " + str(i), description="MLG " + str(i)
                    )
                    mlg_obj.save()

                reader = []

                for x in range(8):
                    if reader_id[x] > 0:
                        readers = [
                            access_bit(mlg[x * 22 : (x * 22) + 22], i)
                            for i in range(22 * 8)
                        ]

                        for r in range(len(readers)):
                            # if data = 1 (means output is ticked) and reader id != 0
                            if readers[r] == 1 and reader_id[x] > 0:
                                MlgSettings.objects.create(
                                    mlg_id=mlg_obj,
                                    reader_id=DeviceReaders.objects.get(
                                        device_zone=reader_id[x]
                                    ),
                                    output_id=DeviceOutputs.objects.get(
                                        device_zone=r + 1
                                    ),
                                )
            i = i + 1
    else:
        print("length of group_all =", 0)


def access_bit(data, num):
    base = int(num / 8)
    shift = num % 8
    return (data[base] & (1 << shift)) >> shift


# Add new mlg
@permission_required("cardholder.add_mlg", raise_exception=True)
def new_mlg(request):
    title = "Add New Multi Lift Access Group"
    form = MlgForm(request.POST or None)
    index_temp = "mlg/index.html"
    if form.is_valid():
        new_obj = form.save()
        setLiftGroupName(new_obj.id - 1, new_obj.name)
        log_addition(request, form, new_obj)
        return redirect("cardholder:mlg_index")
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "form.html", context)


# Edit mlg
@permission_required("cardholder.change_mlg", raise_exception=True)
def edit_mlg(request, pk):
    mlg = get_object_or_404(Mlg, pk=pk)
    title = "Edit Multi Lift Access Group"
    form = MlgForm(request.POST or None, instance=mlg)
    index_temp = "mlg/index.html"
    if form.is_valid():
        old_obj = Mlg.objects.get(pk=mlg.pk)
        new_obj = form.save()
        setLiftGroupName(new_obj.id - 1, new_obj.name)
        log_change(request, form, old_obj, new_obj)
        return redirect("cardholder:mlg_index")
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "form.html", context)


class FieldSet(object):
    def __init__(self, form, fields, legend="", cls=None):
        self.form = form
        self.legend = legend
        self.fields = fields
        self.cls = cls
        self.datalen = len(fields)

    def __iter__(self):
        for name in self.fields:
            field = self.form.fields[name]
            yield BoundField(self.form, field, name)


@permission_required("cardholder.view_mlgsettings", raise_exception=True)
# def mlg_settings(request, pk):
#    mlg = get_object_or_404(Mlg, pk = pk)
#    title = "{0}'s Settings".format(mlg.name)
#    init_output = {}
#    for i in LiftControllerOutputs.objects.values_list('output_id__name', flat = True):
#        if i in MlgSettings.objects.filter(mlg_id = int(pk)).values_list('lift_output_id__output_id__name', flat = True):
#            init_output[i] = True
#    form = MlgSettingsForm(request.POST or None, initial = init_output)
#    readers = LiftControllerOutputs.objects.values_list('reader_id', flat = True).distinct('reader_id')
#    fieldset = []
#    for reader in readers:
#        output = tuple(LiftControllerOutputs.objects.filter(reader_id = reader).order_by('output_id').values_list('output_id__name', flat = True))
#        field = FieldSet(form, output, legend = DeviceReaders.objects.get(id = reader).name)
#       fieldset.append(field)
#    fieldsets = tuple(fieldset)

#    new_mlg = 0
#    if len(MlgSettings.objects.filter(mlg_id = int(pk)).values_list()) == 0: new_mlg = 1
#    print(new_mlg)

#    if form.is_valid():
#        old_obj = Mlg.objects.get(pk=mlg.pk)
#        new_obj = form.save(pk)
#        log_change(request, form, old_obj, mlg)

#        outputs = ['0']*1408
#        lifts = MlgSettings.objects.filter(mlg_id = int(pk))
#        for i in lifts:
#            outputs[(i.lift_output_id.reader_id.device_zone-1)*176+i.lift_output_id.output_id.device_zone-1] = '1'
#        output_groups = [int(''.join(outputs[x:x+8][::-1]), 2) for x in range(0,len(outputs),8)]

#        try:
#            sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
#            send_byte = [0x80, 0xB6, 0x56, int(pk)] + output_groups
#            send_byte = calc_checksum(send_byte)
# print(send_byte)
#            send_byte = bytearray(send_byte)
#            sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
#            sock_udp.close()
#        except:
#            pass

#        return redirect('cardholder:mlg_index')
#    context = {
#        "title": title,
#        "form": form,
#        "fieldsets": fieldsets,
#        "new_mlg": int(new_mlg),
#    }
#    return render(request, "mlg/mlg_settings.html", context)


def mlg_settings(request, pk):
    mlg = get_object_or_404(Mlg, pk=pk)
    title = "{0}'s Settings".format(mlg.name)
    init_output = {}
    for i in LiftControllerOutputs.objects.values_list("output_id__name", flat=True):
        if i in MlgSettings.objects.filter(mlg_id=int(pk)).values_list(
            "output_id__name", flat=True
        ):
            init_output[i] = True
    form = MlgSettingsForm(request.POST or None, initial=init_output)
    readers = LiftControllerOutputs.objects.values_list(
        "reader_id", flat=True
    ).distinct("reader_id")
    fieldset = []
    for reader in readers:
        output = tuple(
            LiftControllerOutputs.objects.filter(reader_id=reader)
            .order_by("output_id")
            .values_list("output_id__name", flat=True)
        )
        field = FieldSet(form, output, legend=DeviceReaders.objects.get(id=reader).name)
        fieldset.append(field)
    fieldsets = tuple(fieldset)

    new_mlg = 0
    if len(MlgSettings.objects.filter(mlg_id=int(pk)).values_list()) == 0:
        new_mlg = 1

    if form.is_valid():
        old_obj = Mlg.objects.get(pk=mlg.pk)
        new_obj = form.save(pk)
        log_change(request, form, old_obj, mlg)

        outputs = ["0"] * 1408
        lifts = MlgSettings.objects.filter(mlg_id=int(pk))
        for i in lifts:
            reader_no = LiftControllerOutputs.objects.get(
                output_id=i.output_id
            ).reader_no
            # outputs[(i.lift_output_id.reader_id.device_zone-1)*176+i.lift_output_id.output_id.device_zone-1] = '1'
            outputs[(reader_no - 1) * 176 + i.output_id.device_zone - 1] = "1"
        output_groups = [
            int("".join(outputs[x : x + 8][::-1]), 2) for x in range(0, len(outputs), 8)
        ]

        try:
            sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            send_byte = [0x80, 0xB6, 0x56, int(pk)] + output_groups
            send_byte = calc_checksum(send_byte)
            # print(send_byte)
            send_byte = bytearray(send_byte)
            sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
            sock_udp.close()
            time.sleep(2)
        except:
            pass

        return redirect("cardholder:mlg_index")
    context = {
        "title": title,
        "form": form,
        "fieldsets": fieldsets,
        "new_mlg": int(new_mlg),
    }
    return render(request, "mlg/mlg_settings.html", context)


# Delete mlg
@permission_required("cardholder.delete_mlg", raise_exception=True)
def delete_mlg(request, pk):
    setLiftGroupName(int(pk) - 1, "")

    # clear mlg setting
    # outputs = [0 for x in range(176)]
    outputs = bytearray([0 for x in range(176)])
    settings_write(LIFTGROUP_FILE_NAME, int(pk) - 1, LIFTGROUP_INFO_BYTES, outputs)

    mlg = get_object_or_404(Mlg, pk=pk)
    mlg.delete()

    log_deletion(request, mlg)
    return redirect("cardholder:mlg_index")


def setLiftGroupName(group_id, name):
    if group_id < LIFTGROUP_MAX_SUM and len(name) < LIFTGROUPNAME_INFO_BYTES:
        name_b = bytes(name, encoding="utf8")
        length = len(name_b)
        data_wr = bytearray(LIFTGROUPNAME_INFO_BYTES)
        for i in range(LIFTGROUPNAME_INFO_BYTES):
            if i < length:
                data_wr[i] = name_b[i]
            else:
                data_wr[i] = 0
        return settings_write(
            LIFTGROUPNAME_FILE_NAME, int(group_id), LIFTGROUPNAME_INFO_BYTES, data_wr
        )
    else:
        return False


# endregion


# region Department


@permission_required("cardholder.view_department", raise_exception=True)
def department_index(request):
    title = "Departments"
    department = Department.objects.all()
    context = {"title": title, "department": department}
    return render(request, "department/index.html", context)


# Add new department
@permission_required("cardholder.add_department", raise_exception=True)
def new_department(request):
    title = "Add New Department"
    form = DepartmentForm(request.POST or None)
    index_temp = "department/index.html"
    if form.is_valid():
        new_obj = form.save()
        log_addition(request, form, new_obj)
        return redirect("cardholder:department_index")
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "department/department_form.html", context)


# Edit department
@permission_required("cardholder.change_department", raise_exception=True)
def edit_department(request, pk):
    department = get_object_or_404(Department, pk=pk)
    title = "Edit Department"
    form = DepartmentForm(request.POST or None, instance=department)
    index_temp = "department/index.html"
    if form.is_valid():
        old_obj = Department.objects.get(pk=department.pk)
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)
        return redirect("cardholder:department_index")
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "department/department_form.html", context)


# Delete department
@permission_required("cardholder.delete_department", raise_exception=True)
def delete_department(request, pk):
    department = get_object_or_404(Department, pk=pk)
    department.delete()
    log_deletion(request, department)
    return redirect("cardholder:department_index")


def department_uag(request):
    department = Department.objects.all()
    uag_list = []
    for i in department:
        id = i.id
        uags = []
        for uag in i.uags.all():
            uags.append(uag.id)
        json_uag = {"id": id, "uags": uags}
        uag_list.append(json_uag)
    return JsonResponse(uag_list, safe=False)


# endregion


# Export/import setting
def import_config(request, type):
    title = "Import Configuration"
    form = ImportConfigurationForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        if type == "uag":
            # handle_uag_config(request.FILES['file'])
            handle_uag_config(request)
            return redirect("cardholder:uag_index")
        elif type == "card":
            handle_card_config(request)
            return redirect("cardholder:cardholder_index")

    context = {"title": title, "form": form, "type": type}
    return render(request, "import/configuration_form.html", context)


@permission_required("cardholder.change_uag", raise_exception=True)
def export_uag_config(request):
    print("EXPORT UAG")
    data = {}
    data["uag"] = []
    url = ""
    try:
        # 1: create config file
        url = settings.MEDIA_ROOT + "/export_configuration/uag_configuration.json"
        if os.path.exists(url):
            os.remove(url)
            os.mknod(url)
        else:
            os.mknod(url)

        all_uag = Uag.objects.all().values()
        # print(all_uag)
        for a in all_uag:
            try:
                a["schedule"] = UagSchedule.objects.get(
                    uag_id_id=a["id"]
                ).reader_schedule
            except:
                a["schedule"] = []
            print(a)
            data["uag"].append(a)

        # print(data)
        # 2: write config into file
        with open(url, "w") as outfile:
            json.dump(data, outfile)
        print("FILE DOWNLOADED")

    except Exception as e:
        print(e)
        pass

    backup_log(request, url, "Uag")
    return HttpResponse(status=204)


def handle_uag_config(request):
    error = ""
    try:
        print("IMPORT UAG")
        file = request.FILES["file"]
        # print(file)
        data = file.read().decode("utf-8")
        jsonData = json.loads(data)
        uag = jsonData[str("uag")]
        uag_id = [m["id"] for m in uag]

        if len(uag_id) != len(set(uag_id)):
            return HttpResponse(status=204)
        else:
            Uag.objects.all().update(name="", description="")
            UagSchedule.objects.all().delete()
            # zero_schedule = [0] * max(DeviceReaders.objects.values_list('device_zone', flat = True))
            # UagSchedule.objects.all().update(reader_schedule = zero_schedule)

            for i in uag:
                Uag.objects.update_or_create(
                    id=i["id"],
                    defaults={"name": i["name"], "description": i["description"]},
                )
                if i["schedule"] != []:
                    # UagSchedule.objects.filter(uag_id_id = i['id']).update(reader_schedule = i['schedule'])
                    UagSchedule.objects.create(
                        reader_schedule=i["schedule"], uag_id_id=i["id"]
                    )

    except Exception as e:
        error = e
        print(e)
        print("FILE CORRUPT")
    restore_log(request, file, "Uag", str(error))


def export_card_config(request):
    print("EXPORT CARD")
    data = {}
    data["cardholder"] = []
    url = ""
    try:
        # 1: create config file
        url = settings.MEDIA_ROOT + "/export_configuration/card_configuration.json"
        if os.path.exists(url):
            os.remove(url)
            os.mknod(url)
        else:
            os.mknod(url)

        all_cardholders = Cardholder.objects.all().values()
        print(all_cardholders)
        for a in all_cardholders:
            a["card"] = CardholderCard.objects.values().get(id=a["card_id"])
            data["cardholder"].append(a)

        # print(data)
        # 2: write config into file
        with open(url, "w") as outfile:
            json.dump(data, outfile)
        print("FILE DOWNLOADED")

    except Exception as e:
        print(e)
        pass

    backup_log(request, url, "Cardholder")
    return HttpResponse(status=204)


def handle_card_config(request):
    error = ""
    try:
        print("IMPORT CARDHOLDER")
        file = request.FILES["file"]
        # print(file)
        data = file.read().decode("utf-8")
        jsonData = json.loads(data)
        cardholder = jsonData[str("cardholder")]
        cardholder_id = [m["id"] for m in cardholder]

        if len(cardholder_id) != len(set(cardholder_id)):
            return HttpResponse(status=204)
        else:
            CardholderCard.objects.all().delete()
            Cardholder.objects.all().delete()
            time.sleep(2)

            for i in cardholder:
                card = i["card"]
                CardholderCard.objects.create(
                    id=card["id"],
                    csn=card["csn"],
                    pin=card["pin"],
                    status=card["status"],
                    function_code=card["function_code"],
                    uag1=card["uag1"],
                    uag2=card["uag2"],
                    uag3=card["uag3"],
                    uag4=card["uag4"],
                    exp_day=card["exp_day"],
                    exp_month=card["exp_month"],
                    exp_year=card["exp_year"],
                    exp_hour=card["exp_hour"],
                    start_day=card["start_day"],
                    start_month=card["start_month"],
                    start_year=card["start_year"],
                    start_hour=card["start_hour"],
                    lag=card["lag"],
                    mlg_id=card["mlg_id"],
                    apb_one=card["apb_one"],
                    apb_two=card["apb_two"],
                    version=card["version"],
                    exp_minute=card["exp_minute"],
                    start_minute=card["start_minute"],
                )
                Cardholder.objects.create(
                    id=i["id"],
                    ch_name=i["ch_name"],
                    card_id=i["card_id"],
                    cardholder_no=i["cardholder_no"],
                    department_id_id=i["department_id_id"],
                )

    except Exception as e:
        error = e
        print(e)
        print("FILE CORRUPT")
    restore_log(request, file, "Cardholder", str(error))


# endregion
