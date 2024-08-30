# Create your views here.
from django.contrib.auth import login as user_login
from django.contrib.auth.decorators import permission_required
from django.db.models import Q
from django.http import HttpResponse, StreamingHttpResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.template.loader import get_template
from django.template import Context

from datetime import date, datetime
from io import BytesIO
from itertools import chain

# from wkhtmltopdf.views import PDFTemplateResponse
import csv

# import pdfkit

from cardholder.models import UagSchedule, CardholderCard
from cardholder.templatetags import cardholder_tags
from hardware.models import DeviceReaders
from monitoring.models import Event
from monitoring.templatetags import event_tags
from setting.models import AccessSchedules
from script.models import Script

from .forms import *
from .models import ScriptAuditLog, AuditLog, ApiAuditLog
from .rpt_printing import PrintPDF, obj_list
from report.forms import api_rpt

# from .rpt_printing import obj_list

# WKHTMLTOPDF_PATH = r'C:/Program Files (x86)/wkhtmltopdf/bin/wkhtmltopdf.exe'


def print_csv(filename, rpt_headers, rpt_data):
    """
    3 arguments needed where ...
    filename is report title and filename,
    rpt_headers is tuple of headers name,
    rpt_data is list of objects(data) needed to be displayed.
    """
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="%s %s.csv"' % (
        filename,
        date.today(),
    )
    writer = csv.writer(response)
    writer.writerow(rpt_headers)
    for row in obj_list(rpt_headers, rpt_data):
        writer.writerow(row)
    return response


# def print_pdf(user, filename, rpt_headers, rpt_data):
#    response = HttpResponse(content_type='application/pdf')
#    response['Content-Disposition'] = 'attachment; filename="%s %s.pdf"' %(filename, date.today())
#    buffer = BytesIO()
#    report = PrintPDF(buffer, 'Letter', user, filename, rpt_headers, rpt_data)
#    pdf = report.print_rpt()
#    response.write(pdf)
#    return response


def export_pdf(rpt_filter, filename, rpt_headers, rpt_data):
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="%s %s.pdf"' % (
        filename,
        date.today(),
    )
    buffer = BytesIO()
    report = PrintPDF(buffer, "A4", rpt_filter, filename, rpt_headers, rpt_data)
    pdf = report.print_rpt()
    response.write(pdf)
    return response


rpt_name_dict = {
    "uag": "Access Group Report",
    "audit": "Audit Report",
    "ch": "Cardholder Report",
    "event": "Event Report",
    "matrix": "Matrix Report",
}


def print_pdf(request, rpt_name):
    config = pdfkit.configuration(wkhtmltopdf=WKHTMLTOPDF_PATH)
    options = {
        "orientation": "Landscape",
        "margin-top": 40,
        "margin-bottom": 20,
        "header-html": "http://"
        + request.get_host()
        + "/report/rpt_header/"
        + rpt_name
        + "/"
        + request.user.login_id,
        "header-spacing": 5,
        "footer-right": "Page [page] of [toPage]",
        "footer-spacing": 5,
        "footer-font-size": 8,
    }
    rpt_url = "http://" + request.get_host() + "/report/pdf/" + rpt_name
    pdf = pdfkit.from_url(rpt_url, False, options=options, configuration=config)
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="%s %s.pdf"' % (
        rpt_name_dict[rpt_name],
        date.today(),
    )
    return response


def rpt_header(request, rpt_title, login_id):
    user = Users.objects.get(login_id=login_id)
    user.backend = "django.contrib.auth.backends.ModelBackend"
    user_login(request, user)
    context = {
        "rpt_title": rpt_name_dict[rpt_title],
        "user": request.user,
        "cur_dt": datetime.strftime(datetime.now(), "%d %b %Y %H:%M:%S %p"),
    }
    return render(request, "reports/rpt_header.html", context)


def uag_pdf(request):
    total_rd = DeviceReaders.objects.count()
    uags = []
    for uag in Uag.objects.exclude(name="").order_by("id").values_list("id", flat=True):
        try:
            rd_sch = UagSchedule.objects.get(uag_id=uag).reader_schedule
            if len(rd_sch) < total_rd:
                rd_sch = rd_sch + [0] * (total_rd - len(rd_sch))
            else:
                rd_sch = rd_sch
        except:
            rd_sch = [0] * total_rd
        for dz, sch in enumerate(rd_sch):
            data_obj = {}
            data_obj["UAG"] = Uag.objects.get(id=uag).name
            data_obj["Device"] = DeviceReaders.objects.get(device_zone=dz + 1).name
            if sch == 0:
                data_obj["Schedule"] = "-"
            else:
                data_obj["Schedule"] = AccessSchedules.objects.get(id=sch).name
            uags.append(data_obj)
    context = {
        "uags": uags,
    }
    return render(request, "reports/uag_pdf.html", context)


def uag_report(request):
    title = "Access Group Report"
    rpt_headers = ("UAG", "Device", "Schedule")
    rpt_filter = [
        [
            "Printed Time:",
            datetime.strftime(datetime.now(), "%d %b %Y %H:%M:%S %p"),
            "Printed by:",
            request.user,
        ]
    ]
    # total_rd = DeviceReaders.objects.count()
    total_rd = DeviceReaders.objects.filter(is_active=True).count()
    rpt_data = []
    for uag in Uag.objects.exclude(name="").order_by("id").values_list("id", flat=True):
        try:
            rd_sch = UagSchedule.objects.get(uag_id=uag).reader_schedule
            if len(rd_sch) < total_rd:
                rd_sch = rd_sch + [0] * (total_rd - len(rd_sch))
            else:
                rd_sch = rd_sch
        except:
            rd_sch = [0] * total_rd
        for dz, sch in enumerate(rd_sch):
            data_obj = {}
            data_obj["UAG"] = Uag.objects.get(id=uag).name
            data_obj["Device"] = DeviceReaders.objects.get(device_zone=dz + 1).name
            if sch == 0:
                data_obj["Schedule"] = "-"
            else:
                data_obj["Schedule"] = AccessSchedules.objects.get(id=sch).name
            rpt_data.append(data_obj)
    # print(rpt_data)
    if "CSV" in request.GET:
        return print_csv(title, rpt_headers, rpt_data)
    elif "PDF" in request.GET:
        return export_pdf(rpt_filter, title, rpt_headers, rpt_data)
        # return print_pdf(request, "uag")
    # uag_basic_f = UagBasicRptForm(request.POST or None)
    # uag_detail_f = UagDetailRptForm(request.POST or None)
    context = {
        "title": title,
        # "uag_basic_f": uag_basic_f,
        # "uag_detail_f": uag_detail_f,
    }
    return render(request, "reports/uag.html", context)


# def audit_pdf(request, data):
#    print(data)
# total_rd = DeviceReaders.objects.count()
# devices = [{} for _ in range(total_rd)]
# for uag in Uag.objects.exclude(name = "").values_list('id', flat = True):
#    try:
#        rd_sch = UagSchedule.objects.get(uag_id = uag).reader_schedule
#        if len(rd_sch) < total_rd:
#            rd_sch = rd_sch + [0]*(total_rd-len(rd_sch))
#        else:
#            rd_sch = rd_sch
#    except:
#        rd_sch = [0]*total_rd
#    for i in range(total_rd):
#        devices[i]["Device"] = DeviceReaders.objects.get(device_zone = i + 1).name
#        if rd_sch[i] == 0:
#            devices[i][Uag.objects.get(id = uag).name] = "-"
#        else:
#            devices[i][Uag.objects.get(id = uag).name] = AccessSchedules.objects.get(id = rd_sch[i]).name
# rpt_header = list(devices[0].keys())
# rpt_header.remove("Device")
# context = {
#    "rpt_header": sorted(rpt_header),
#    "devices": devices,
# }
# return render(request, 'reports/matrix_pdf.html', context)


def audit_report(request):
    title = "Audit Report"
    form = AuditRptForm(request.POST or None)
    if form.is_valid():
        if form.cleaned_data["user"]:
            filter_user = Q(user_id=form.cleaned_data["user"])
            user = form.cleaned_data["user"]
        else:
            filter_user = Q()
            user = None
        if form.cleaned_data["activity"]:
            filter_activity = Q(action_type=form.cleaned_data["activity"])
            activity = form.cleaned_data["activity"]
        else:
            filter_activity = Q()
            activity = None
        if form.cleaned_data["from_date"] and form.cleaned_data["to_date"]:
            filter_date = Q(
                performed_on__range=(
                    form.cleaned_data["from_date"],
                    form.cleaned_data["to_date"],
                )
            )
            start_date = datetime.strftime(
                form.cleaned_data["from_date"], "%Y-%m-%d %H:%M:%S"
            )
            end_date = datetime.strftime(
                form.cleaned_data["to_date"], "%Y-%m-%d %H:%M:%S"
            )
        else:
            filter_date = Q()
            start_date = None
            end_date = None
        filter_data = AuditLog.objects.filter(
            filter_user & filter_activity & filter_date
        )
        rpt_headers = (
            "Audit Date",
            "User",
            "IP Address",
            "Type",
            "Active Form",
            "Audit Message",
        )
        rpt_data = [{} for _ in range(len(filter_data))]
        for i in range(len(filter_data)):
            rpt_data[i]["Audit Date"] = datetime.strftime(
                filter_data[i].performed_on, "%Y-%m-%d %H:%M:%S"
            )
            rpt_data[i]["User"] = filter_data[i].user_id
            rpt_data[i]["IP Address"] = filter_data[i].ip_address
            rpt_data[i]["Type"] = filter_data[i].action_type
            rpt_data[i]["Active Form"] = filter_data[i].content_type
            rpt_data[i]["Audit Message"] = filter_data[i].object_repr
        # print(rpt_data)
        rpt_filter = [
            [
                "Printed Time:",
                datetime.strftime(datetime.now(), "%d %b %Y %H:%M:%S"),
                "Printed by:",
                request.user,
            ],
            ["Start Date:", start_date, "User:", user],
            ["End Date:", end_date, "Activity:", activity],
        ]
        if "CSV" in request.POST:
            return print_csv(title, rpt_headers, rpt_data)
        elif "PDF" in request.POST:
            return export_pdf(rpt_filter, title, rpt_headers, rpt_data)
            # options = {
            #    'orientation': 'Landscape',
            #    'margin-top': 40,
            #    'margin-bottom': 20,
            #    'header-html': 'http://' + request.get_host() + '/report/rpt_header/audit/' + request.user.login_id,
            #    'header-spacing': 5,
            #    'footer-right': 'Page [page] of [toPage]',
            #    'footer-spacing': 5,
            #    'footer-font-size': 8,
            #    }
            # response = PDFTemplateResponse(request=request,
            #                           template='reports/audit_pdf.html',
            #                           filename="%s %s.pdf" %(rpt_name_dict['audit'], date.today()),
            #                           context= {'audit': rpt_data,
            #                                     'user': form.cleaned_data["user"],
            #                                     'activity': form.cleaned_data["activity"],
            #                                     'from_date': form.cleaned_data["from_date"],
            #                                     'to_date': form.cleaned_data["to_date"],},
            #                           show_content_in_browser=False,
            #                           cmd_options=options,
            #                           )
            # return response
    context = {
        "form": form,
        "title": title,
    }
    return render(request, "reports/audit.html", context)


def cardholder_report(request):
    title = "Cardholder Report"
    form = CardholderRptForm(request.POST or None)
    if form.is_valid():
        # if form.cleaned_data["ch_department"]:
        #    filter_department = Q(department_id = form.cleaned_data["user"])
        #    department = form.cleaned_data["ch_department"]
        # else:
        #    filter_department = Q()
        #    department = None
        # if form.cleaned_data["csn_value"]:
        #    filter_csn = Q(csn__contains = form.cleaned_data["csn_value"])
        #    csn = form.cleaned_data["csn_value"]
        # else:
        #    filter_csn = Q()
        #    csn = None
        form_data = form.cleaned_data
        if form_data["filter_criteria"]:
            if form_data["filter_criteria"] == "department":
                ch = Cardholder.objects.filter(
                    department_id=form_data["ch_department"]
                ).values_list("card_id", flat=True)
                ch_card = CardholderCard.objects.filter(id__in=ch)
            elif form_data["filter_criteria"] == "csn":
                ch_card = CardholderCard.objects.filter(
                    csn__contains=form_data["csn_value"].upper()
                )
        else:
            ch_card = CardholderCard.objects.all()
        rpt_data = [{} for _ in range(len(ch_card))]
        for i in range(len(rpt_data)):
            rpt_data[i]["Name"] = event_tags.cardholder_name(ch_card[i].csn)
            rpt_data[i]["Card ID"] = ch_card[i].csn
            rpt_data[i]["Exp. Datetime"] = (
                event_tags.event_dt(
                    ch_card[i].exp_day,
                    ch_card[i].exp_month,
                    ch_card[i].exp_year,
                    ch_card[i].exp_hour,
                    0,
                    0,
                )
                if ch_card[i].exp_year
                else "-"
            )
            rpt_data[i]["UAG1"] = (
                Uag.objects.get(id=ch_card[i].uag1).name if ch_card[i].uag1 else "-"
            )
            rpt_data[i]["UAG2"] = (
                Uag.objects.get(id=ch_card[i].uag2).name if ch_card[i].uag2 else "-"
            )
            rpt_data[i]["UAG3"] = (
                Uag.objects.get(id=ch_card[i].uag3).name if ch_card[i].uag3 else "-"
            )
            rpt_data[i]["UAG4"] = (
                Uag.objects.get(id=ch_card[i].uag4).name if ch_card[i].uag4 else "-"
            )
            rpt_data[i]["Isolate"] = cardholder_tags.fc_bit(
                ch_card[i].function_code, "is_isolate"
            )
        # print(rpt_data)
        rpt_headers = (
            "Name",
            "Card ID",
            "Exp. Datetime",
            "UAG1",
            "UAG2",
            "UAG3",
            "UAG4",
            "Isolate",
        )
        rpt_filter = [
            [
                "Printed Time:",
                datetime.strftime(datetime.now(), "%d %b %Y %H:%M:%S %p"),
                "Printed by:",
                request.user,
            ]
        ]
        if "CSV" in request.POST:
            return print_csv(title, rpt_headers, rpt_data)
        elif "PDF" in request.POST:
            return export_pdf(rpt_filter, title, rpt_headers, rpt_data)
            # options = {
            #    'orientation': 'Landscape',
            #    'margin-top': 40,
            #    'margin-bottom': 20,
            #    'header-html': 'http://' + request.get_host() + '/report/rpt_header/ch/' + request.user.login_id,
            #    'header-spacing': 5,
            #    'footer-right': 'Page [page] of [toPage]',
            #    'footer-spacing': 5,
            #    'footer-font-size': 8,
            #    }
            # response = PDFTemplateResponse(request=request,
            #                           template='reports/cardholder_pdf.html',
            #                           filename="%s %s.pdf" %(rpt_name_dict['ch'], date.today()),
            #                           context= {'cardholder': rpt_data},
            #                           show_content_in_browser=False,
            #                           cmd_options=options,
            #                           )
            # return response
    context = {
        "form": form,
        "title": title,
    }
    return render(request, "reports/cardholder.html", context)


def custom_report(request):
    title = "Custom Report"
    context = {
        "title": title,
    }
    return render(request, "reports/custom.html", context)


def device_report(request):
    title = "Device Report"
    context = {
        "title": title,
    }
    return render(request, "reports/device.html", context)


def event_report(request):
    title = "Event Report"
    form = EventRptForm(request.POST or None)
    if form.is_valid():
        filter_data = form.cleaned_data
        # print(filter_data)
        all_devices = list(
            chain(
                filter_data["rd"].values_list("name", flat=True),
                filter_data["input"].values_list("name", flat=True),
                filter_data["output"].values_list("name", flat=True),
            )
        )
        print("+++++++filter data rd", filter_data["rd"])
        if filter_data["rd"] or filter_data["input"] or filter_data["output"]:
            filter_rd = Event.objects.filter(
                devicetype=1,
                deviceid__in=filter_data["rd"].values_list("device_zone", flat=True),
            )
            print("------- filter rd", filter_rd)
            filter_in = Event.objects.filter(
                devicetype=2,
                deviceid__in=filter_data["input"].values_list("device_zone", flat=True),
            )
            filter_out = Event.objects.filter(
                devicetype=3,
                deviceid__in=filter_data["output"].values_list(
                    "device_zone", flat=True
                ),
            )
            filter_device = filter_rd | filter_in | filter_out
        else:
            # all_devices = None
            filter_device = Event.objects.all()
        if filter_data["from_date"] and filter_data["to_date"]:
            st_date = str(filter_data["from_date"])[0:19]
            ed_date = str(filter_data["to_date"])[0:19]
            st_date = st_date + "+00:00"
            ed_date = ed_date + "+00:00"
            # filter_event = filter_device.filter(event_time__range=(filter_data["from_date"], filter_data["to_date"]))
            filter_event = filter_device.filter(event_time__range=(st_date, ed_date))
            start_date = datetime.strftime(
                filter_data["from_date"], "%Y-%m-%d %H:%M:%S"
            )
            end_date = datetime.strftime(filter_data["to_date"], "%Y-%m-%d %H:%M:%S")
        else:
            filter_event = filter_device.order_by("id")[:100]
            start_date = None
            end_date = None

        filter_event = filter_event.order_by("event_time")
        # rpt_headers = ('Event Datetime', 'Controller', 'Device', 'Event Message', 'Cardholder Name', 'Card ID')
        rpt_headers = (
            "Event Datetime",
            "Device",
            "Event Message",
            "Cardholder Name",
            "Card ID",
        )
        rpt_data = [{} for _ in range(len(filter_event))]
        for i in range(len(filter_event)):
            rpt_data[i]["Event Datetime"] = datetime.strftime(
                filter_event[i].event_time, "%Y-%m-%d %H:%M:%S"
            )
            # rpt_data[i]["Controller"] = "P900"
            rpt_data[i]["Device"] = event_tags.device_tag(
                filter_event[i].deviceid, filter_event[i].devicetype
            )
            rpt_data[i]["Event Message"] = event_tags.event_message(
                filter_event[i].devicetype,
                filter_event[i].eventid,
                filter_event[i].deviceid,
            )
            rpt_data[i]["Cardholder Name"] = event_tags.cardholder_name(
                filter_event[i].cardid
            )
            rpt_data[i]["Card ID"] = filter_event[i].cardid
        # print(rpt_data)
        rpt_filter = [
            [
                "Printed Time:",
                datetime.strftime(datetime.now(), "%d %b %Y %H:%M:%S %p"),
                "Printed by:",
                request.user,
            ],
            ["Start Date:", start_date, "End Date", end_date],
            ["Devices:", ", ".join(all_devices)],
        ]
        if "CSV" in request.POST:
            return print_csv(title, rpt_headers, rpt_data)
        elif "PDF" in request.POST:
            return export_pdf(rpt_filter, title, rpt_headers, rpt_data)
            # options = {
            #    'orientation': 'Landscape',
            #    'margin-top': 40,
            #    'margin-bottom': 20,
            #    'header-html': 'http://' + request.get_host() + '/report/rpt_header/event/' + request.user.login_id,
            #    'header-spacing': 5,
            #    'footer-right': 'Page [page] of [toPage]',
            #    'footer-spacing': 5,
            #    'footer-font-size': 8,
            #    }
            # response = PDFTemplateResponse(request=request,
            #                           template='reports/event_pdf.html',
            #                           filename="%s %s.pdf" %(rpt_name_dict['event'], date.today()),
            #                           context= {'event': rpt_data,
            #                                     'rd': ", ".join(filter_data["rd"].values_list('name', flat = True)),
            #                                     'input': ", ".join(filter_data["input"].values_list('name', flat = True)),
            #                                     'output': ", ".join(filter_data["output"].values_list('name', flat = True)),
            #                                     'from_date': form.cleaned_data["from_date"],
            #                                     'to_date': form.cleaned_data["to_date"],},
            #                           show_content_in_browser=False,
            #                           cmd_options=options,
            #                           )
            # return response
    context = {
        "form": form,
        "title": title,
    }
    return render(request, "reports/event.html", context)


def matrix_pdf(request):
    total_rd = DeviceReaders.objects.count()
    devices = [{} for _ in range(total_rd)]
    for uag in Uag.objects.exclude(name="").order_by("id").values_list("id", flat=True):
        try:
            rd_sch = UagSchedule.objects.get(uag_id=uag).reader_schedule
            if len(rd_sch) < total_rd:
                rd_sch = rd_sch + [0] * (total_rd - len(rd_sch))
            else:
                rd_sch = rd_sch
        except:
            rd_sch = [0] * total_rd
        for i in range(total_rd):
            devices[i]["Device"] = DeviceReaders.objects.get(device_zone=i + 1).name
            if rd_sch[i] == 0:
                devices[i][Uag.objects.get(id=uag).name] = "-"
            else:
                devices[i][Uag.objects.get(id=uag).name] = AccessSchedules.objects.get(
                    id=rd_sch[i]
                ).name
    rpt_header = list(devices[0].keys())
    rpt_header.remove("Device")
    context = {
        "rpt_header": sorted(rpt_header),
        "devices": devices,
    }
    return render(request, "reports/matrix_pdf.html", context)


def matrix_report(request):
    title = "Matrix Report"
    uags = Uag.objects.exclude(name="").order_by("id").values_list("name", flat=True)
    rpt_headers = ("Device",) + tuple(uags)
    rpt_filter = [
        [
            "Printed Time:",
            datetime.strftime(datetime.now(), "%d %b %Y %H:%M:%S %p"),
            "Printed by:",
            request.user,
        ]
    ]
    total_rd = DeviceReaders.objects.filter(is_active=True).count()
    all_rd = DeviceReaders.objects.filter(is_active=True)
    rpt_data = [{} for _ in range(total_rd)]
    for uag in Uag.objects.exclude(name="").order_by("id").values_list("id", flat=True):
        try:
            rd_sch = UagSchedule.objects.get(uag_id=uag).reader_schedule
            if len(rd_sch) < total_rd:
                rd_sch = rd_sch + [0] * (total_rd - len(rd_sch))
            else:
                rd_sch = rd_sch
        except:
            rd_sch = [0] * total_rd

        i = 0
        # for i in range(total_rd):
        for rd in all_rd:
            # rpt_data[i]["Device"] = DeviceReaders.objects.get(device_zone = i + 1).name
            rpt_data[i]["Device"] = rd.name
            if rd_sch[i] == 0:
                rpt_data[i][Uag.objects.get(id=uag).name] = "-"
            else:
                rpt_data[i][Uag.objects.get(id=uag).name] = AccessSchedules.objects.get(
                    id=rd_sch[i]
                ).name
            i = i + 1
    # print(rpt_data)
    if "CSV" in request.GET:
        return print_csv(title, rpt_headers, rpt_data)
    elif "PDF" in request.GET:
        return export_pdf(rpt_filter, title, rpt_headers, rpt_data)
        # return print_pdf(request, "matrix")
    context = {
        "title": title,
    }
    return render(request, "reports/matrix.html", context)


def script_audit_report(request):
    title = "Script Audit Report"
    form = ScriptRptForm(request.POST or None)
    if form.is_valid():
        filter_data = form.cleaned_data
        # print(filter_data["rd"])
        all_devices = list(
            chain(
                filter_data["rd"].values_list("name", flat=True),
                filter_data["input"].values_list("name", flat=True),
                filter_data["script"].values_list("name", flat=True),
            )
        )

        # print('+++++++all devices', all_devices)
        script_id = []
        for i in range(len(filter_data["script"])):
            script_id.append(Script.objects.get(name=filter_data["script"][i]).id)

        print("script id", script_id)

        if filter_data["rd"] or filter_data["input"] or filter_data["script"]:
            # print('filter script', filter_data["script"])
            filter_rd = ScriptAuditLog.objects.filter(
                devicetype=1,
                deviceid__in=filter_data["rd"].values_list("device_zone", flat=True),
            )
            # print('------- filter rd', filter_rd)
            filter_in = ScriptAuditLog.objects.filter(
                devicetype=2,
                deviceid__in=filter_data["input"].values_list("device_zone", flat=True),
            )
            # print('------- filter in', filter_in)
            filter_sc = ScriptAuditLog.objects.filter(scriptid__in=script_id)
            # print('------- filter sc', filter_sc)
            filter_device = filter_rd | filter_in | filter_sc
        else:
            # all_devices = None
            filter_device = ScriptAuditLog.objects.all()

        if filter_data["from_date"] and filter_data["to_date"]:
            st_date = str(filter_data["from_date"])[0:19]
            ed_date = str(filter_data["to_date"])[0:19]
            st_date = st_date + "+00:00"
            ed_date = ed_date + "+00:00"
            # filter_event = filter_device.filter(date_time__range=(filter_data["from_date"], filter_data["to_date"]))
            filter_event = filter_device.filter(date_time__range=(st_date, ed_date))
            start_date = datetime.strftime(
                filter_data["from_date"], "%Y-%m-%d %H:%M:%S"
            )
            end_date = datetime.strftime(filter_data["to_date"], "%Y-%m-%d %H:%M:%S")
        else:
            filter_event = filter_device.order_by("id")[:100]
            start_date = None
            end_date = None

        filter_event = filter_event.order_by("date_time")
        # print('filter event', filter_event)
        rpt_headers = (
            "Datetime",
            "Script Name",
            "Status",
            "Device",
            "Device ID",
            "Card ID",
            "Event Code",
        )
        rpt_data = [{} for _ in range(len(filter_event))]

        for i in range(len(filter_event)):
            print("SCRIPT ID", filter_event[i].scriptid)

        for i in range(len(filter_event)):
            rpt_data[i]["Datetime"] = datetime.strftime(
                filter_event[i].date_time, "%Y-%m-%d %H:%M:%S"
            )
            # rpt_data[i]["Script Name"] = Script.objects.get(pk=filter_event[i].scriptid)
            rpt_data[i]["Script Name"] = filter_event[i].scriptname
            print("Script name", rpt_data[i]["Script Name"])
            rpt_data[i]["Status"] = filter_event[i].status
            rpt_data[i]["Device"] = event_tags.device_tag(
                filter_event[i].deviceid, filter_event[i].devicetype
            )
            rpt_data[i]["Device ID"] = filter_event[i].deviceid
            # rpt_data[i]["Cardholder Name"] = event_tags.cardholder_name(filter_event[i].cardid)
            rpt_data[i]["Card ID"] = filter_event[i].card_no
            rpt_data[i]["Event Code"] = filter_event[i].eventcode

        rpt_filter = [
            [
                "Printed Time:",
                datetime.strftime(datetime.now(), "%d %b %Y %H:%M:%S %p"),
                "Printed by:",
                request.user,
            ],
            ["Start Date:", start_date, "End Date", end_date],
            ["Devices:", ", ".join(all_devices)],
        ]

        if "CSV" in request.POST:
            return print_csv(title, rpt_headers, rpt_data)
        elif "PDF" in request.POST:
            return export_pdf(rpt_filter, title, rpt_headers, rpt_data)

    context = {
        "form": form,
        "title": title,
    }
    return render(request, "reports/script_audit.html", context)


def api_audit_report(request):
    title = "API Audit Report"
    form = ApiRptForm(request.POST or None)
    if form.is_valid():
        filter_data = form.cleaned_data
        all_api = list(filter_data["api"])

        # print('+++++++all APIs', all_api)

        if filter_data["api"]:
            filter_api = ApiAuditLog.objects.filter(api_name__in=filter_data["api"])
            # print('------- filter api', filter_api)
            filter_device = filter_api
        else:
            # all_devices = None
            filter_device = ApiAuditLog.objects.all()

        if filter_data["from_date"] and filter_data["to_date"]:
            st_date = str(filter_data["from_date"])[0:19]
            ed_date = str(filter_data["to_date"])[0:19]
            st_date = st_date + "+00:00"
            ed_date = ed_date + "+00:00"
            # filter_event = filter_device.filter(api_date_time__range=(filter_data["from_date"], filter_data["to_date"]))
            filter_event = filter_device.filter(api_date_time__range=(st_date, ed_date))
            start_date = datetime.strftime(
                filter_data["from_date"], "%Y-%m-%d %H:%M:%S"
            )
            end_date = datetime.strftime(filter_data["to_date"], "%Y-%m-%d %H:%M:%S")
        else:
            filter_event = filter_device.order_by("id")[:100]
            start_date = None
            end_date = None

        filter_event = filter_event.order_by("api_date_time")
        # print('filter event', filter_event)
        rpt_headers = (
            "Datetime",
            "API Name",
            "Device Type",
            "Device ID",
            "Card ID",
            "IP Address",
        )
        rpt_data = [{} for _ in range(len(filter_event))]

        for i in range(len(filter_event)):
            rpt_data[i]["Datetime"] = datetime.strftime(
                filter_event[i].api_date_time, "%Y-%m-%d %H:%M:%S"
            )
            rpt_data[i]["API Name"] = filter_event[i].api_name
            rpt_data[i]["Device Type"] = filter_event[i].api_devicetype
            rpt_data[i]["Device ID"] = filter_event[i].api_deviceid
            rpt_data[i]["Card ID"] = filter_event[i].api_card_no
            rpt_data[i]["IP Address"] = filter_event[i].api_ip_addr

        rpt_filter = [
            [
                "Printed Time:",
                datetime.strftime(datetime.now(), "%d %b %Y %H:%M:%S %p"),
                "Printed by:",
                request.user,
            ],
            ["Start Date:", start_date, "End Date", end_date],
            ["APIs:", ", ".join(all_api)],
        ]

        if "CSV" in request.POST:
            return print_csv(title, rpt_headers, rpt_data)
        elif "PDF" in request.POST:
            return export_pdf(rpt_filter, title, rpt_headers, rpt_data)

    context = {
        "form": form,
        "title": title,
    }
    return render(request, "reports/api_audit.html", context)
