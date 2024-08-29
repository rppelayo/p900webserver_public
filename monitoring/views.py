# Create your views here.
from django.core.paginator import Paginator, PageNotAnInteger
from django.contrib.auth.decorators import permission_required
from django.db.models import Max
from django.http import JsonResponse, HttpResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.utils import timezone

from datetime import datetime
from itertools import chain
from psycopg2._json import json
from time import strftime, gmtime
import socket, time, struct, sys

from .forms import NewFloorplanForm, FloorplanDeviceForm, NewKonvaFloorplanForm, KonvaFloorplanDeviceForm, KonvaFloorplanSectorForm, KonvaFloorplanCommandForm
from .models import Event, FloorPlans, Alarm, KonvaFloorPlans
from .templatetags import event_tags
from cardholder.models import CardholderCard
from general.models import EventType
from hardware.models import DeviceInputs, DeviceOutputs, DeviceReaders, SystemMode
from report.audit_log import log_addition, log_change, log_deletion
from django.contrib import messages
from django.conf import settings
import os
import itertools
import threading

#from twisted.internet import task, reactor
#timeout = 3.0


MAX_EVENT = 50000
MAX_DISPLAYEVENT = 50
latest_eventid = 0
#event_type = list(EventType.objects.all())
dev_event_type = EventType.objects.all().values()
latest_event = []

latest_alarmid = 0

UDPHOST = 'localhost';
UDPPORT = 50001;

# NTP server 
#def getNTPTime(host = "asia.pool.ntp.org"):
#    port = 123
#    buf = 1024
#    address = (host,port)
#    msg = '\x1b' + 47 * '\0'

    # reference time (in seconds since 1900-01-01 00:00:00)
#    TIME1970 = 2208988800 #2208988800L # 1970-01-01 00:00:00

    # connect to server
#    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) 
#    print('MSG: ')
#    print(msg)
#    print('ADDRESS: ')
#    print(address)
#    client.sendto(msg.encode(), address)
#    msg, address = client.recvfrom( buf )

#    t = struct.unpack( "!12I", msg )[10]
#    t -= TIME1970
#    return time.ctime(t).replace("  "," ")


#region Floorplan

#region Floorplan Monitoring

@permission_required('monitoring.view_floorplans', raise_exception = True)
def floorplan_view(request, pk = None):
    floorplan_id = FloorPlans.objects.order_by('id').values_list('id', flat = True)
    if pk:
        floorplan = get_object_or_404(FloorPlans, pk = pk)
    else:
        try:
            floorplan = FloorPlans.objects.first()
        except:
            floorplan = None
    context = {
        "floorplan_id": floorplan_id,
        "floorplan": floorplan,
    }
    return render(request, "floorplan/index.html", context)
    
def konva_test(request, pk = None):
    #floorplan_id = FloorPlans.objects.order_by('id').values_list('id', flat = True)
    #if pk:
    #    floorplan = get_object_or_404(FloorPlans, pk = pk)
    #else:
    #    try:
    #        floorplan = FloorPlans.objects.first()
    #    except:
    #        floorplan = None
    context = {
        #"floorplan_id": floorplan_id,
        #"floorplan": floorplan,
    }
    return render(request, "floorplan/konva_test.html", context)


#def dev_prop(request):
#    type = request.GET.get("devicetype")
#    deviceid = request.GET.get("deviceid")
#    devicestatus = request.GET.get("status")
    #print(devicestatus)
#    try:
#        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
#    except socket.error:
#        print('Failed to create socket')
#        return HttpResponse(status = 204)

#    if type == "Reader":
#        device = DeviceReaders.objects.get(pk = deviceid)
        #status = device.get_reader_status_display()
#        type_id = [1, 5]
#        send_byte = [0x80, 0x07, 0x78, 0x53, 0x52] #Reader Status
#    elif type == "Input":
#        device = DeviceInputs.objects.get(pk = deviceid)
        #status = device.get_input_status_display()
#        type_id = [2]
#        send_byte = [0x80, 0x07, 0x78, 0x53, 0x49] #Input Status
#    else:
#        device = DeviceOutputs.objects.get(pk = deviceid)
        #status = device.get_output_status_display()
#        type_id = [3]
#        send_byte = [0x80, 0x07, 0x78, 0x53, 0x4F] #Output Status
#    send_byte = calc_checksum(send_byte)
#    send_byte = bytearray(send_byte)
    
#    try : 
#        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
#        recvdata = recv_timeout(sock_udp)
#        status = int.from_bytes(recvdata[(4+int(deviceid)):(4+int(deviceid))+1], 'big', signed=False)            
#        if type == "Reader":
#            device_mode = status & 0x07
#            device_status = status & 0x78 
#        elif type == "Input":
#            device_status = status & 0x2f 
#            if status & 0x40:
#                device_mode = 1  #'ARM'
#            else:
#                device_mode = 0  #'DISARM'
#        else:
#            if status & 0x40:
#                device_status = 1  #"Activated"
#            else:
#                device_status = 0  #"Deactivated"
#            device_mode = status & 0x2f
        
#    except:
#        print("error")
#        pass
#    try:
#        event = Event.objects.filter(devicetype__in = type_id, deviceid = device.device_zone).last()
#    except:
#        event = None

#    img_path = "/media/icons/" + type + "/" + type + "-G.png"
    #device_status = device_status
    #device_mode = device_mode
#    context = {
#        "type": type,
#        "device": device,
#        "status": device_status,
#        "mode": device_mode,
#        "event": event,
#        "img_path": img_path,
#    }
#    return render(request, "floorplan/dev_prop.html", context)


#@permission_required('monitoring.change_floorplans', raise_exception = True)
#def floorplan_design(request, pk = None):
#    title = "Edit Mode"
#    floorplan_id = FloorPlans.objects.order_by('id').values_list('id', flat = True)
#    if pk:
#        floorplan = get_object_or_404(FloorPlans, pk = pk)
#    else:
#        try:
#            floorplan = FloorPlans.objects.first()
#        except:
#            floorplan = None
#    context = {
#        "title": title,
#        "floorplan_id": floorplan_id,
#        "floorplan": floorplan,
#    }
#    return render(request, "floorplan/floorplan_design.html", context)

#endregion

#region Floorplan Design

@permission_required('monitoring.add_floorplans', raise_exception = True)
def new_floorplan(request):
    title = "New Floor Plan"
    form = NewFloorplanForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        new_obj = form.save()
        log_addition(request, form, new_obj)
        #print(FloorPlans.objects.get(name = form.cleaned_data['name']).id)
        return redirect("monitoring:floorplan_design", pk = FloorPlans.objects.get(name = form.cleaned_data['name']).id)
    context = {
        "title": title,
        "form": form
    }
    return render(request, "floorplan/floorplan_form.html", context)


@permission_required('monitoring.change_floorplans', raise_exception = True)
def edit_floorplan(request, pk):
    floorplan = get_object_or_404(FloorPlans, pk = pk)
    title = "Replace / Delete Floor Plan"
    form = NewFloorplanForm(request.POST or None, request.FILES or None, instance = floorplan)
    old_obj = FloorPlans.objects.get(pk = floorplan.pk)
    if form.is_valid():
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)
        #print(FloorPlans.objects.get(name = form.cleaned_data['name']).id)
        return redirect("monitoring:floorplan_design", pk = FloorPlans.objects.get(name = form.cleaned_data['name']).id)
    context = {
        "floorplan": floorplan,
        "title": title,
        "form": form
    }
    return render(request, "floorplan/floorplan_form.html", context)


@permission_required('monitoring.delete_floorplans', raise_exception = True)
#def del_floorplan(request, pk):
#    floorplan = get_object_or_404(FloorPlans, pk = pk)
#    floorplan.img_path.delete()
#    floorplan.delete()
#    log_deletion(request, floorplan)
#    return redirect("monitoring:floorplan_design")
    

@permission_required('monitoring.change_floorplans', raise_exception = True)
def new_floorplan_dev(request):
    title = "New Device"
    form = FloorplanDeviceForm(request.POST or None)
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    if form.is_valid():
        dev_data = form.cleaned_data
        #print(dev_data)
        floorplan = FloorPlans.objects.get(pk = dev_data['floorplan_id'])
        dev_data['key'] = dev_data['type'] + ":" + str(dev_data['deviceid'])
        dev_data['size'] = "32 32"
        dev_data['loc'] = str(dev_data['loc_x']) + " " + str(dev_data['loc_y'])
        if dev_data['type'] == "Reader":
            device = DeviceReaders.objects.get(pk = dev_data['deviceid'])
            send_byte = [0x80, 0x07, 0x78, 0x53, 0x52] #Reader Status
        elif dev_data['type'] == "Input":
            device = DeviceInputs.objects.get(pk = dev_data['deviceid'])
            send_byte = [0x80, 0x07, 0x78, 0x53, 0x49] #Input Status
        elif dev_data['type'] == "Output":
            device = DeviceOutputs.objects.get(pk = dev_data['deviceid'])
            send_byte = [0x80, 0x07, 0x78, 0x53, 0x4F] #Output Status
        send_byte = calc_checksum(send_byte)
        send_byte = bytearray(send_byte)
        try :          
            sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
            recvdata = recv_timeout(sock_udp)
            status = int.from_bytes(recvdata[(4+dev_data['deviceid']):(4+dev_data['deviceid'])+1], 'big', signed=False)            
            if status & 0x80:
                device_isolate = 'Isolate'
            else:
                device_isolate = 'Normal'
        except:
            pass
        dev_data['status'] = device_isolate
        unused_data = ('rd', 'input', 'output', 'loc_x', 'loc_y', 'floorplan_id')
        for k in unused_data:
            dev_data.pop(k, None)
        #print(dev_data)
        floorplan.coordinates['nodeDataArray'].append(dev_data)
        new_obj = floorplan.save()
        log_change(request, form, None, new_obj)
        #return redirect("monitoring:floorplan_design", pk = floorplan.id)
        return HttpResponse(status = 204)
    context = {
        "title": title,
        "form": form,
    }
    return render(request, "floorplan/floorplan_dev_form.html", context)


@permission_required('monitoring.change_floorplans', raise_exception = True)
def update_device(request, pk):
    coordinates = json.loads(request.POST.get('coordinates'))
    #print(coordinates)
    new_obj = FloorPlans.objects.filter(pk = pk).update(coordinates = coordinates)
    log_change(request, None, None, new_obj)
    return HttpResponse(status = 204)

#endregion

#endregion


def recv_timeout(the_socket,timeout=2):
    the_socket.setblocking(0)
    total_data=[];recvdata='';begin=time.time()
    while 1:
        #if you got some data, then break after wait sec
        if total_data and time.time()-begin>timeout:
            break
        #if you got no data at all, wait a little longer
        elif time.time()-begin>timeout*2:
            break
        try:
            recvdata=the_socket.recv(500)           
            if recvdata:
#                 total_data.append(recvdata)
#                 begin=time.time()
                break
            else:
                time.sleep(0.1)
        except:
            pass
    data = 0
    for i in range(0, len(recvdata)-2, 1):
        data += int.from_bytes(recvdata[i:i+1], 'big', signed=False)
    total_len = len(recvdata)
    cal_checksum_one =  (data >>7) & 0x7f
    checksum_one = int.from_bytes(recvdata[(total_len-2):(total_len-2)+1], 'big', signed=False)
    cal_checksum_two =  data & 0x7f     
    checksum_two = int.from_bytes(recvdata[(total_len-1):(total_len-1)+1], 'big', signed=False)
    if cal_checksum_one == checksum_one and cal_checksum_two == checksum_two:
#         print("Sucess")
        return recvdata
    else:
        return ''
    

def calc_checksum(list_data):   
#     total= 0; 
#     string = string.decode("hex")
#     for i in range(len(string)) :
#         total = total + ord(string[i])
#          
#     checksum = hex((total >> 7) & 0x7f )[2:].zfill(2) + hex(total & 0x7f)[2:].zfill(2)
    total = sum(list_data) 
    #print(total)
    list_data.extend([(total >> 7) & 0x7f, total & 0x7f, 0x73, 0x7c])  
    list_data.insert(0, 0xf5)
    list_data.insert(0, 0xfa)    
    #print(list_data)
    return list_data


def event_test(request):
    event = Event.objects.order_by('-id')[:50]
    context = {
        'event': event,
        }
    return render(request, "testing.html", context)


#region Event

@permission_required('monitoring.view_event', raise_exception = True)
def event_view(request):
    global latest_eventid  
    event=[]
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    send_byte = [0x80, 0x07, 0x78, 0x21, 0x00]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    try:        
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
        #print('Socket Error')
        recvdata = recv_timeout(sock_udp)
        command = recvdata[3]
        subcommand = recvdata[4]
        if command != 33 or subcommand != 1:
            return HttpResponse(status = 204)
        record_event = int.from_bytes(recvdata[5:5+4], 'big', signed=False)
        total_event = int.from_bytes(recvdata[9:9+4], 'big', signed=False) 
        if total_event: 
            latest_eventid = record_event          
            if total_event >= MAX_EVENT:
                if record_event >= MAX_DISPLAYEVENT:
                    event = Event.objects.filter(id__range = ((record_event-MAX_DISPLAYEVENT)+1, record_event))[::-1]
                else:  
                    event = Event.objects.filter(id__range = (1, record_event))[::-1]              
                    event_ext = Event.objects.order_by('-id')[:(MAX_DISPLAYEVENT-record_event)]
#                     event = chain(event_lst,event_ext) 
                    event.extend(event_ext)
#                     print(record_event)
#                     print(total_event) 
            else:    
                event = Event.objects.order_by('-id')[:MAX_DISPLAYEVENT] 
            paginator = Paginator(event, 20)
            page = request.GET.get('page')
            try:
                event = paginator.page(page)
            except PageNotAnInteger:
                event = paginator.page(1)
        
        events = []
        for e in event:
            events.append({'id':e.id,
            'cardid':e.cardid,
            'eventid':e.eventid,
            'event_time':str(e.event_time)[0:19],
            'zone':e.zone,
            'deviceid': e.deviceid,
            'devicetype': e.devicetype
            }) 
        
        context = {
                    'event': events,
                    'has_previous': event.has_previous,
                    'has_next': event.has_next,
                    'previous_page_number': event.previous_page_number,
                    'number': event.number,
                    'paginator': event.paginator,
                    'next_page_number': event.next_page_number
            }
        sock_udp.close()
        return render(request, "event/index.html", context)
    
    except:          
        sock_udp.close()
        return HttpResponse(status = 204)

#@permission_required('monitoring.view_event', raise_exception = True)
#def event_json(request):
#    events = Event.objects.all().order_by('-eventkey')[:10]
#    print(events[0].eventkey)
#    events_list = []
#    for event in events:
#        eventkey = event.eventkey
#        date = event_tags.event_dt(event.date, event.month, event.year, event.hour, event.min, event.sec)
#        event_message = event_tags.event_message(event.devicetype, event.id, event.cardid)
#        device_tag = event_tags.device_tag(event.deviceidmsb, event.deviceidlsb, event.devicetype)
#        cardid = event_tags.cardholder_name(event.cardid)
#        json_event = {'eventkey':eventkey, 'date':date, 'event_message':event_message, 'device_tag': device_tag, 'cardid':cardid}
#        events_list.append(json_event)
#    event_data = {}
#    event_data['aaData'] = events_list
#    return JsonResponse(event_data, safe=False)


def event_update(request):
    global latest_eventid   
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    send_byte = [0x80, 0x07, 0x78, 0x21, 0x00]
    send_byte = calc_checksum(send_byte)
    #print(send_byte)
    send_byte = bytearray(send_byte)
    #print(send_byte)
   
    try :          
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
        recvdata = recv_timeout(sock_udp)
        command = recvdata[3]
        subcommand = recvdata[4]
        if command != 33 or subcommand != 1:
            return HttpResponse(status = 204)
        record_event = int.from_bytes(recvdata[5:5+4], 'big', signed=False)
        
        if record_event != latest_eventid or latest_eventid == 0:
            if latest_eventid == 0:
                latest_eventid = record_event
            else:
                latest_eventid += 1
                if latest_eventid > MAX_EVENT:
                    latest_eventid = 1
#             print(latest_eventid)    
            event = Event.objects.get(pk=latest_eventid)
           
            eventkey = event.id
            datevalue = str(event.event_time)
            datevalue = datevalue[0:19]            
            event_message = event_tags.event_message(event.devicetype, event.eventid, event.deviceid)
            device_tag = event_tags.device_tag(event.deviceid, event.devicetype)
            cardid = event_tags.cardholder_name(event.cardid)
            backcolor = event_tags.event_backcolor(event.devicetype, event.eventid)
            color = event_tags.event_iconcolor(event.devicetype, event.eventid)
            icon = event_tags.event_iconname(event.devicetype, event.eventid)
#             event_data = [{'eventkey':eventkey}, {'datevalue':datevalue},{'event_message':event_message}, {'device_tag': device_tag}, {'cardid':cardid}]
            event_data = {'eventkey':eventkey, 'datevalue':datevalue,'event_message':event_message, 'device_tag': device_tag, 'cardid':cardid, 'backcolor':backcolor, 'color':color, 'icon':icon}
            sock_udp.close()
            return HttpResponse(json.dumps(event_data), content_type='application/json')
        else:
            sock_udp.close()
            return HttpResponse(status = 204)
    except: 
        sock_udp.close()
        return HttpResponse(status = 204)

#endregion


#region Alert

alert_dict = {}            # Restore event(key): Alarm event(value)
alert_dict['3D'] = '3E'    # ACU AC Fail
alert_dict['3B'] = '3C'    # ACU Battery Normal/Low
alert_dict['39'] = '3A'    # ACU Fire Alarm
alert_dict['43'] = '42'    # ACU Tamper
#alert_dict['2A'] = '1A'    # Door Contact OC
#alert_dict['2B'] = '1B'    # Door Contact SC
alert_dict['28'] = '18'    # Door Force
alert_dict['27'] = '17'    # DOTL
#alert_dict['29'] = '19'    # Exit Button
#alert_dict['2E'] = '1E'    # Exit Button SC
alert_dict['26'] = '16'    # Fire
alert_dict['22'] = '12'    # Input 2
alert_dict['23'] = '13'    # Input 3
alert_dict['24'] = '14'    # Input 4
alert_dict['21'] = '11'    # Input
alert_dict['25'] = '10'    # Reader Tamper
alert_dict['2C'] = '1C'    # Remote Button
#alert_dict['RESTORE'] = 'DOWN'    # ACU Communication Restore/No Response


# Alert index page
def alert_view(request):
    global latest_alarmid
    #print(os.path.expanduser("~"))
    is_refresh = request.POST.get('is_refresh')
    alarms = Alarm.objects.exclude(id = 0)
    if alarms:
        latest_alarmid = alarms.last().id
    #print('alert_view')
    #print(latest_alarmid)
    alerts = []
    for e in alarms:
        #alerts.append({'id':e.id, 'event_code':e.event_code, 'event_time':e.event_time, 'deviceid':e.deviceid, 'devicetype':e.devicetype, 'ack':e.is_acknowledge, 'reset':e.is_restore})
        #print(e.event_time)
        #print(datetime.strftime(timezone.localtime(e.event_time), '%Y-%m-%d %H:%M:%S'))
        #print(str(e.event_time)[0:19])
        #print('DATE')
        alerts.append({'id':e.id,
                       'event_code':e.event_code,
                       #'datevalue':datetime.strftime(timezone.localtime(e.event_time), '%Y-%m-%d %H:%M:%S'),
                       'datevalue':str(e.event_time)[0:19],
                       'event_msg':event_tags.event_message(e.devicetype, e.event_code, e.deviceid), 
                       'device': event_tags.device_tag(e.deviceid, e.devicetype), 
                       'backcolor':event_tags.event_backcolor(e.devicetype, e.event_code), 
                       'color':event_tags.event_iconcolor(e.devicetype, e.event_code), 
                       'icon':event_tags.event_iconname(e.devicetype, e.event_code), 
                       'ack': e.is_acknowledge,
                       'devicetag': str(e.devicetype) + '_' + str(e.deviceid) })
    if is_refresh:
        return HttpResponse(json.dumps(alerts), content_type = "application/json")
    else:
        context = {
            'alerts': alerts,
        }
        return render(request, "alert/index.html", context)


def acknowledge_alert(request):
    #print(request.POST.get('id'))
    Alarm.objects.filter(id = request.POST.get('id')).update(is_acknowledge = True)
    return HttpResponse(status = 204)


def acknowledge_all(request):
    Alarm.objects.exclude(id = 0).update(is_acknowledge = True)
    return HttpResponse(json.dumps(list(Alarm.objects.exclude(id = 0).values_list('id', flat = True))), content_type = "application/json")


def reset_alert(request):
    alarm = get_object_or_404(Alarm, pk = (request.POST.get('id')))
    if alarm.is_restore:
        alarm.delete()
        return HttpResponse(json.dumps(True), content_type = 'application/json')
    return HttpResponse(status = 204)


def reset_all(request):
    reset_alarm = Alarm.objects.filter(is_restore = True)
    reset_ids = list(reset_alarm.values_list('id', flat = True))
    reset_alarm.delete()
    return HttpResponse(json.dumps(reset_ids), content_type = 'application/json')


#def alert_update(request):
#    first_alarm = Alarm.objects.filter(id = 0)
#    event_codes = Alarm.objects.values_list('event_code', flat = True)
#    try:
#        #if first_alarm[0].event_id:    # Check if there is any event having id or datetime greater than first alarm object's event_id or event_time
#        #    events = Event.objects.filter(id__gt = first_alarm[0].event_id)
#        #else:
        
#        events = Event.objects.filter(event_time__gt = first_alarm[0].event_time)
        
#        if events:    # If there is any event found, update the last event id and datetime to first alarm object for the next checking
#            #print(events)
#            event_list = []
#            last_e = events.last()
#            #tz = timezone.get_current_timezone()
#            #first_alarm.update(event_id = last_e.id, event_time = tz.normalize(last_e.event_time.astimezone(tz)))
#            first_alarm.update(event_id = last_e.id, event_time = timezone.localtime(last_e.event_time))
#            for e in events:
#                if e.eventid in list(alert_dict.keys()) and event_tags.event_type(e.devicetype, e.eventid).event_category_id_id == 5:    # If it's a RESTORE event in alert_dict
#                    Alarm.objects.filter(event_code = alert_dict[e.eventid], deviceid = e.deviceid, devicetype = e.devicetype).update(is_restore = True)
#                elif e.eventid in list(alert_dict.values())+['03', '0F'] and event_tags.event_type(e.devicetype, e.eventid).system_alarm:    # If it's a ALARM event in alert_dict
#                    if e.eventid in ['03', '0F']:
#                        restore_status = True
#                    else:
#                        restore_status = False
#                    obj, created = Alarm.objects.update_or_create(event_code = e.eventid, deviceid = e.deviceid, devicetype = e.devicetype, defaults = {'event_id': e.id, 'event_time': e.event_time, 'is_acknowledge': False, 'is_restore': restore_status})
#                    #if created:
#                    event_obj = {'id':obj.id, 
#                                 'event_code': obj.event_code,
#                                 'datevalue':str(timezone.localtime(obj.event_time))[0:19],
#                                 'event_msg':event_tags.event_message(obj.devicetype, obj.event_code, obj.deviceid), 
#                                 'device': event_tags.device_tag(obj.deviceid, obj.devicetype), 
#                                 'backcolor':event_tags.event_backcolor(obj.devicetype, obj.event_code), 
#                                 'color':event_tags.event_iconcolor(obj.devicetype, obj.event_code), 
#                                 'icon':event_tags.event_iconname(obj.devicetype, obj.event_code), 
#                                 'ack': obj.is_acknowledge}
#                    event_list.append(event_obj)
#            return HttpResponse(json.dumps(event_list), content_type = "application/json")
#        return HttpResponse(status = 204)
#    except:
#        print('Alarm with "0" id doesn\'t exist!')
#        return HttpResponse(status = 204)


def scheduler_alert_update():
    try:
        first_alarm = Alarm.objects.filter(id = 0)
        #event_codes = Alarm.objects.values_list('event_code', flat = True)
        events = Event.objects.filter(event_time__gt = first_alarm[0].event_time).order_by('event_time')
        if events: 
            for e in events:
                if e.eventid in list(alert_dict.keys()) and event_tags.event_type(e.devicetype, e.eventid).event_category_id_id == 5:    # If it's a RESTORE event in alert_dict
                    Alarm.objects.filter(event_code = alert_dict[e.eventid], deviceid = e.deviceid, devicetype = e.devicetype).update(is_restore = True)
                    first_alarm.update(event_id = e.id, event_time = timezone.localtime(e.event_time))
                    break
                elif e.eventid in list(alert_dict.values())+['03', '0F'] and event_tags.event_type(e.devicetype, e.eventid).system_alarm:    # If it's a ALARM event in alert_dict
                    if e.eventid in ['03', '0F']:
                        restore_status = True
                    else:
                        restore_status = False
                    #obj, created = Alarm.objects.update_or_create(event_code = e.eventid, deviceid = e.deviceid, devicetype = e.devicetype, defaults = {'event_id': e.id, 'event_time': e.event_time, 'is_acknowledge': False, 'is_restore': restore_status})
                    
                    #previously, system store multiple alarm for each device, now only one alarm record per device
                    old_obj = Alarm.objects.filter(deviceid = e.deviceid, devicetype = e.devicetype)
                    if old_obj:
                       old_obj.delete()
                    
                    Alarm.objects.create(deviceid = e.deviceid, devicetype = e.devicetype, event_code = e.eventid, event_id = e.id, event_time = e.event_time, is_acknowledge = False, is_restore = restore_status)
                    
                    first_alarm.update(event_id = e.id, event_time = timezone.localtime(e.event_time))
                    break      
    except Exception as e:
        print('Exception for scheduler::::')
        print(e)
        #print('Alarm with "0" id doesn\'t exist!')
        pass

def alert_update(request):  
    global latest_alarmid
    try : 
        print('ALERT UPDATE')
        print(latest_alarmid)
        event_list = []
        alarms = Alarm.objects.filter(id__gt = latest_alarmid)
        print(alarms)
        if alarms:
            latest_alarmid = alarms.last().id
            for obj in alarms:
                event_obj = {
                'id': obj.id,
                'event_code': obj.event_code,
                #'datevalue': str(timezone.localtime(obj.event_time))[0:19],
                'datevalue': str(obj.event_time)[0:19],
                'event_msg':event_tags.event_message(obj.devicetype, obj.event_code, obj.deviceid), 
                'device': event_tags.device_tag(obj.deviceid, obj.devicetype), 
                'backcolor':event_tags.event_backcolor(obj.devicetype, obj.event_code), 
                'color':event_tags.event_iconcolor(obj.devicetype, obj.event_code), 
                'icon':event_tags.event_iconname(obj.devicetype, obj.event_code), 
                'ack': obj.is_acknowledge,
                'devicetag': str(obj.devicetype) + '_' + str(obj.deviceid)
                }
                event_list.append(event_obj)            
            return HttpResponse(json.dumps(event_list), content_type='application/json')
        else:
            return HttpResponse(status = 204)
    except Exception as e:
        print('ALERT UPDATE ERROR:')
        print(e)
        return HttpResponse(status = 204)
        
#endregion


#region Dashboard

def dashboard_view(request):
    eth0addr =""
    eth0gw = ""
    eth0mask = ""  
    eth0mac = ""  
    eth1addr = ""
    eth1gw = ""
    eth1mask =""
   
    with open('/etc/network/interfaces') as infile:
        device = 0
        for line in infile:
            if line.strip():
                words = line.split()
                try:
                    if words[1] == 'eth0':
                        device = 1
                    if words[1] == 'eth1':
                        device = 2
                    if device == 1:  
                        if words[0] == 'address':     
                            eth0addr = words[1];
                        elif words[0] == 'netmask': 
                            eth0mask = words[1];
                        elif words[0] == 'gateway': 
                            eth0gw = words[1];
                    elif device == 2:  
                        if words[0] == 'address':     
                            eth1addr = words[1];
                        elif words[0] == 'netmask': 
                            eth1mask = words[1];
                        elif words[0] == 'gateway': 
                            eth1gw = words[1];  
                except ValueError:
                    pass
    try:
        eth0mac = open('/sys/class/net/eth0/address').readline()
    except:
        eth0mac = "00:00:00:00:00:00"
    ethhost = socket.gethostname()
    logname = 'root'
    eth0data = {'addr':eth0addr, 'gw':eth0gw, 'mask':eth0mask, 'mac':eth0mac, 'hostname':ethhost, 'logname':logname}
    kernal = SystemMode.objects.get(id = 3).information
    api = SystemMode.objects.get(id = 5).information
    #web_server = SystemMode.objects.get(id = 6).information
    web_server = settings.VERSION

    versioninfo = {'kernal':kernal,'api':api, 'web_server':web_server}
    databaseinfo = {}
    dipswitchinfo = {}
    #totalNoOfCards = CardholderCard.objects.aggregate(Max('id'))['id__max']
    totalNoOfCards = CardholderCard.objects.count()
    #print(totalNoOfCards)
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)          
        update_no = 1
        send_byte = [0x80, 0x08, 0x78, 0x44, 0x55, update_no] #database update
        send_byte = calc_checksum(send_byte)
        send_byte = bytearray(send_byte)     
        try :          
            sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
            recvdata = recv_timeout(sock_udp) 
            sock_udp.close()
            command = chr(recvdata[3])
            subcommand = chr(recvdata[4])
            if command != 'D' or subcommand != 'U':
                return HttpResponse(status = 204)
#             totalNoOfCards = int.from_bytes(recvdata[5:5+4], 'big', signed=False)
#             eventRecordPtr = int.from_bytes(recvdata[9:9+4], 'big', signed=False)
#             eventSendPtr = int.from_bytes(recvdata[13:13+4], 'big', signed=False)
#             if eventSendPtr > eventRecordPtr:
#                 eventbalance = (MAX_EVENT - eventSendPtr)+eventRecordPtr
#             else:
#                 eventbalance = eventRecordPtr - eventSendPtr
            eventbalance = int.from_bytes(recvdata[13:13+4], 'big', signed=False)
            temp_flag = int.from_bytes(recvdata[17:17+1], 'big', signed=False)
            if temp_flag:
                operationmode = 'Secondary'
            else:
                operationmode = 'Primary'
            remoteip=""
            temp_flag = int.from_bytes(recvdata[18:18+1], 'big', signed=False)
            if temp_flag:
                clientstatus = 'Yes'
                tmp_ip = []
                for i in range(0,4):
                    tmp_ip.append(int.from_bytes(recvdata[(19+i):(19+i)+1], 'big', signed=False))                    
                remoteip = ".".join(str(x) for x in tmp_ip)
            else:
                clientstatus = 'No'
            temp_flag = int.from_bytes(recvdata[23:23+1], 'big', signed=False)
            if temp_flag & 0x01:   lss = 'Enable'     
            else: lss = 'Disable'
            if temp_flag & 0x02:osdp = 'Enable'              
            else: osdp = 'Disable'
            if temp_flag & 0x08:defaultmode = 'Enable'
            else: defaultmode = 'Disable'    
            dipswitchinfo = {'lssmode':lss, 'osdpmode':osdp, 'testmode':'Disable', 'defaultmode':defaultmode}
            databaseinfo = {'operationmode':operationmode,'totalNoOfCards':totalNoOfCards,'eventbalance':eventbalance,
                            'clientstatus':clientstatus,'remoteip':remoteip,'uag':1024,'schedule':128,
                            'holiday':120,'group':54,'ea':54}       
        except:
            sock_udp.close()
    
    except socket.error:
        print('Failed to create socket')    
    
    context={'dipswitchinfo' : dipswitchinfo,'versioninfo': versioninfo,'eth0data' : eth0data,'databaseinfo':databaseinfo}
    return render(request, "dashboard/index.html", context)


def dashinput_view(request):
#    max_event = Event.objects.aggregate(Max('id'))['id__max']
#    max_cardid = CardholderCard.objects.aggregate(Max('id'))['id__max']
#    if not max_cardid:
#        max_cardid = 0
#    if not max_event:
#        max_event = 0
##     event_per = 100.0 * max_event / 300000
##     cardid_per = 100.0 * max_cardid / 300000
##     space_per = 100.0 -(event_per + cardid_per)
##    print("maximum event :%d and maximum cardholder %d\n" % (max_event, max_cardid))
##    data = [{'category': 'MemorySpace', 'value': space_per },{'category': 'CardID', 'value': cardid_per},{'category': 'Event', 'value': event_per}]
#    data = [{'category': 'CardID', 'value': max_cardid},{'category': 'Event', 'value': max_event}]
#    return HttpResponse(json.dumps(data), content_type='application/json')
    #totalNoOfCards = CardholderCard.objects.aggregate(Max('id'))['id__max']
    totalNoOfCards = CardholderCard.objects.count()
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)          
        update_no = 1
        send_byte = [0x80, 0x08, 0x78, 0x44, 0x55, update_no] #database update
        send_byte = calc_checksum(send_byte)
        send_byte = bytearray(send_byte)     
        try :          
            sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
            recvdata = recv_timeout(sock_udp) 
            sock_udp.close()
            command = chr(recvdata[3])
            subcommand = chr(recvdata[4])
            if command != 'D' or subcommand != 'U':
                return HttpResponse(status = 204)
#             totalNoOfCards = int.from_bytes(recvdata[5:5+4], 'big', signed=False)
#             eventRecordPtr = int.from_bytes(recvdata[9:9+4], 'big', signed=False)
#             eventSendPtr = int.from_bytes(recvdata[13:13+4], 'big', signed=False)
#             if eventSendPtr > eventRecordPtr:
#                 eventbalance = (MAX_EVENT - eventSendPtr)+eventRecordPtr
#             else:
#                 eventbalance = eventRecordPtr - eventSendPtr
            eventbalance = int.from_bytes(recvdata[13:13+4], 'big', signed=False)
            temp_flag = int.from_bytes(recvdata[17:17+1], 'big', signed=False)
            if temp_flag:
                operationmode = 'Secondary'
            else:
                operationmode = 'Primary'
            
            remoteip=""
            temp_flag = int.from_bytes(recvdata[18:18+1], 'big', signed=False)
            if temp_flag:
                clientstatus = 'Yes'
                tmp_ip = []
                for i in range(0,4):
                    tmp_ip.append(int.from_bytes(recvdata[(19+i):(19+i)+1], 'big', signed=False))                    
                remoteip = ".".join(str(x) for x in tmp_ip)
            else:
                clientstatus = 'No'
            databaseinfo = {'operationmode':operationmode,'totalNoOfCards':totalNoOfCards,'eventbalance':eventbalance,
                            'clientstatus':clientstatus,'remoteip':remoteip,'uag':1024,'schedule':128,
                            'holiday':120,'group':54,'ea':54}
            return HttpResponse(json.dumps(databaseinfo), content_type='application/json')    
        except:
            sock_udp.close()
            return HttpResponse(status = 204)
    
    except socket.error:
        print('Failed to create socket') 
        return HttpResponse(status = 204)


def dashinput_mode(request):
#    modestatus = "Master Mode"
    time_now = strftime("%a,%d %b %Y %H:%M:%S", gmtime())
#    mode_dict = [{'mode': modestatus},{'time': time_now}]
    time_update = {'time': time_now}
    #if __name__ == "__main__":
        #print('TEST')
    # time_update = {'time': getNTPTime()}
    return HttpResponse(json.dumps(time_update), content_type='application/json')

#endregion

#konva region
#@permission_required('monitoring.view_floorplans', raise_exception = True)
def konva_view(request, pk = None):
    floorplan_id = KonvaFloorPlans.objects.order_by('id').values_list('id', flat = True)
    if pk:
        floorplan = get_object_or_404(KonvaFloorPlans, pk = pk)
    else:
        try:
            floorplan = KonvaFloorPlans.objects.filter(is_main = True).first()
            if not floorplan:
                floorplan = KonvaFloorPlans.objects.first()
        except:
            floorplan = None
    
    if floorplan != None:
        #getEventLatest()
        new_floorplan = update_device_status(floorplan.id)
        KonvaFloorPlans.objects.filter(pk = floorplan.id).update(coordinates = new_floorplan)   
        floorplan = KonvaFloorPlans.objects.get(pk = floorplan.id)
    
    context = {
        "floorplan_id": floorplan_id,
        "floorplan": floorplan,
    }
    return render(request, "floorplan/konva_index.html", context)
  
def konva_import(request, pk = None): #aka floorplan_design
    title = "Edit Mode"
    floorplan_id = KonvaFloorPlans.objects.order_by('id').values_list('id', flat = True)
    #floorplan_list = KonvaFloorPlans.objects.order_by('id').values('id', 'name') 
    if pk:
        floorplan = get_object_or_404(KonvaFloorPlans, pk = pk)
    else:
        try:
            floorplan = KonvaFloorPlans.objects.filter(is_main = True).first()
            if not floorplan:
                floorplan = KonvaFloorPlans.objects.first()
            
    
        except:
            floorplan = None
    
    if floorplan != None:
        #getEventLatest()
        new_floorplan = update_device_status(floorplan.id)
        KonvaFloorPlans.objects.filter(pk = floorplan.id).update(coordinates = new_floorplan)   
        floorplan = KonvaFloorPlans.objects.get(pk = floorplan.id)
    
    context = {
        "title": title,
        "floorplan_id": floorplan_id,
        "floorplan": floorplan,
    }
    
    return render(request, "floorplan/konva_import.html", context)

@permission_required('monitoring.add_floorplans', raise_exception = True)
def new_konva(request):
    title = "New Floor Plan"
    form = NewKonvaFloorplanForm(request.POST or None, request.FILES or None)
    
    #check if main floorplan already exists
    main_exists = False
    if KonvaFloorPlans.objects.filter(is_main = True).exists():
        main_exists = True
    
    if form.is_valid():
        new_obj = form.save()
        log_addition(request, form, new_obj)
        #print(KonvaFloorPlans.objects.get(name = form.cleaned_data['name']).id)
        return redirect("monitoring:konva_import", pk = KonvaFloorPlans.objects.get(name = form.cleaned_data['name']).id)
        
    context = {
        "title": title,
        "form": form,
        "main_exists": main_exists
    }
    return render(request, "floorplan/floorplan_form.html", context)

@permission_required('monitoring.change_floorplans', raise_exception = True)   
def new_konva_dev(request):
    title = "New Device"
    form = KonvaFloorplanDeviceForm(request.POST or None)
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204) 
    
    context = {
        "title": title,
        "form": form,
    }
     
    if request.method == 'POST':
        if form.is_valid():
            data = {'is_exists': False}
            dev_data = form.cleaned_data
            floorplan = KonvaFloorPlans.objects.get(pk = dev_data['floorplan_id'])
      
            key = dev_data['type'] + ":" + str(dev_data['deviceid'])
            #floorplan_devices = KonvaFloorPlans.objects.get(id = dev_data['floorplan_id']).coordinates["children"][0]["children"]
            floorplan_devices = KonvaFloorPlans.objects.get(id = dev_data['floorplan_id']).coordinates["children"]
            try:
                for i in floorplan_devices:
                    if i["attrs"]["id"] == key: 
                        print('DATA EXISTS')
                        data = {
                            'is_exists': True,
                            'error_message': str(dev_data['devicename']) + ' already existed in floorplan'
                        }
                        return JsonResponse(data)
            except Exception as e:
                print(e)
                    
            if dev_data['type'] == "Reader":
                device = DeviceReaders.objects.get(pk = dev_data['deviceid'])
                send_byte = [0x80, 0x07, 0x78, 0x53, 0x52] #Reader Status
            elif dev_data['type'] == "Input":
                device = DeviceInputs.objects.get(pk = dev_data['deviceid'])
                send_byte = [0x80, 0x07, 0x78, 0x53, 0x49] #Input Status
            elif dev_data['type'] == "Output":
                device = DeviceOutputs.objects.get(pk = dev_data['deviceid'])
                send_byte = [0x80, 0x07, 0x78, 0x53, 0x4F] #Output Status
            send_byte = calc_checksum(send_byte)
            send_byte = bytearray(send_byte)
            try :          
                sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
                recvdata = recv_timeout(sock_udp)
                status = int.from_bytes(recvdata[(4+dev_data['deviceid']):(4+dev_data['deviceid'])+1], 'big', signed=False)            
                if status & 0x80:
                    device_isolate = 'Isolate'
                else:
                    device_isolate = 'Normal'
            except:
                pass

            data_dev = {
                "className": "Image",
                "attrs": {
                    "x": 600,
                    "y": 400,
                    "width": 32,
                    "height": 32,
                    "draggable": True,
                    "deviceid": dev_data['deviceid'],
                    "name": "device",
                    "type": dev_data['type'],
                    "status": device_isolate,
                    "id": dev_data['type'] + ":" + str(dev_data['deviceid']),
                    "devicename": dev_data['devicename'],
                    "active_alarm": False
                }
            }
        
            #floorplan.coordinates['children'][0]['children'].append(data_dev)
            floorplan.coordinates['children'].append(data_dev)
            new_obj = floorplan.save()
            log_change(request, form, None, new_obj)
            #return HttpResponse(status = 204)
            return JsonResponse(data)
            
    return render(request, "floorplan/floorplan_dev_form.html", context)

@permission_required('monitoring.change_floorplans', raise_exception = True)
def update_konva(request, pk):
    #coordinates = json.loads(request.POST.get('coordinates'))
    coordinates = request.POST.get('coordinates')
    coordinates = json.loads(coordinates)
    label_coordinates = request.POST.get('label_coordinates')
    label_coordinates = json.loads(label_coordinates)
    new_obj = KonvaFloorPlans.objects.filter(pk = pk).update(coordinates = coordinates, label_coordinates = label_coordinates)
    #log_change(request, None, old_obj, new_obj)
    return HttpResponse(status = 204)

def update_device_status(id):
    floorplan_devices = KonvaFloorPlans.objects.get(id = id).coordinates["children"]
    floorplan_attrs = KonvaFloorPlans.objects.get(id = id).coordinates["attrs"]
    device_status = []
    
    #reader_fault = EventType.objects.filter(event_source = 'Reader', event_category_id_id = 3).values_list('event_code', flat = True)
    #input_fault = EventType.objects.filter(event_source = 'Input', event_category_id_id = 3).values_list('event_code', flat = True)
    #reader_alarm = EventType.objects.filter(event_source = 'Reader', event_category_id_id = 2).values_list('event_code', flat = True)
    #input_alarm = EventType.objects.filter(event_source = 'Input', event_category_id_id = 2).values_list('event_code', flat = True)
    #reader_restored = EventType.objects.filter(event_source = 'Reader', event_category_id_id = 5).values_list('event_code', flat = True)
    
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    send_byte_reader = [0x80, 0x07, 0x78, 0x53, 0x52] #Reader Status
    send_byte_input = [0x80, 0x07, 0x78, 0x53, 0x49] #Input Status
    send_byte_output = [0x80, 0x07, 0x78, 0x53, 0x4F] #Output Status
    
    send_byte_reader = calc_checksum(send_byte_reader)
    send_byte_input = calc_checksum(send_byte_input)
    send_byte_output = calc_checksum(send_byte_output)
    
    send_byte_reader = bytearray(send_byte_reader)
    send_byte_input = bytearray(send_byte_input)
    send_byte_output = bytearray(send_byte_output)
    
    try :          
        sock_udp.sendto(send_byte_reader, (UDPHOST, UDPPORT))
        recvdata_reader = recv_timeout(sock_udp)
        
        sock_udp.sendto(send_byte_input, (UDPHOST, UDPPORT))
        recvdata_input = recv_timeout(sock_udp)
        
        sock_udp.sendto(send_byte_output, (UDPHOST, UDPPORT))
        recvdata_output = recv_timeout(sock_udp)        
    except:
        recvdata_reader = None
        recvdata_input = None
        recvdata_output = None
        pass
    sock_udp.close() 
    
    for i in floorplan_devices:
        #if i["className"] == 'Image' and i["attrs"]["id"] != 'floorplanImage':
        if i["className"] == 'Image' and i["attrs"]["name"] == 'device':
            type = i["attrs"]["type"]
            deviceid = i["attrs"]["deviceid"]
            ori_status = i["attrs"]["status"]
            status = 'Normal'
            active_alarm = False
                   
            if type == "Reader":
                type_id = [1, 5]
                recvdata = recvdata_reader
            elif type == "Input":
                type_id = [2]
                recvdata = recvdata_input
            else:
                type_id = [3]
                recvdata = recvdata_output
     
            ### 1. get normal/isolate status:
            status = int.from_bytes(recvdata[(4+int(deviceid)):(4+int(deviceid))+1], 'big', signed=False)            
            if status & 0x80:
                status = 'Isolate'
            else:
                status = 'Normal'   

            ### 2. get status from event table:
            if status == 'Normal':
                if type == "Reader" or type == "Input":
                    #event = Event.objects.filter(devicetype__in = type_id, deviceid = deviceid).last() #get the latest status of device 
                    #event = latestevent_contains(deviceid, type_id)
                  
                    #if event:
                    #    alarm = Alarm.objects.filter(deviceid = event['deviceid'], devicetype = event['devicetype']).last() # get only latest and one alarm detail
                    #    if event['eventid'] in list(alert_dict.keys()):
                    #        if type == "Reader" and event['eventid'] in reader_restored:
                	#            if alert_dict[event['eventid']] in reader_fault:
                	#                status = 'Fault'
                	#                active_alarm = False
                	#            else:
                	#                status = 'Normal'
                	#                active_alarm = False
                    #    elif event['eventid'] in list(alert_dict.values())+['03', '0F']:
                    #        if type == "Reader" and event['eventid'] in reader_alarm:
                    #            status = 'Alarm'
                    #            active_alarm = True
                    #        elif type == "Input" and event['eventid'] in input_alarm:
                    #            status = 'Alarm'
                    #            active_alarm = True
                    #    else:
                    #        if type == "Reader":
                    #            if event['eventid'] in reader_fault:
                    #                status = 'Fault'
                    #            elif event['eventid'] in reader_alarm:
                    #                status = 'Alarm'
                    #            else:
                    #                status = 'Normal'
                    #        else:
                    #            if event['eventid'] in input_fault:
                    #                status = 'Fault'
                    #            elif event['eventid'] in input_alarm:
                    #               status = 'Alarm'
                    #            else:
                    #                status = 'Normal'
                    alarm = Alarm.objects.filter(deviceid = deviceid, devicetype__in = type_id).last() # get only latest and one alarm detail
                    if alarm: # if event is still not been reset
                	    status = 'Alarm'
                	    if alarm.is_acknowledge: # if alarm is acknowledged by user
                	        active_alarm = False
                	    else:
                	        active_alarm = True
            i["attrs"]["status"] = status
            i["attrs"]["active_alarm"] = active_alarm
        device_status.append(i)
    new_konva = {"attrs":{"draggable": True},"className":"Layer","children":[{"attrs":{"x":50,"y":50,"id":"floorplanImage"},"className":"Image"}]} 
    new_konva["attrs"] = floorplan_attrs
    new_konva["children"] = device_status
    return new_konva
        
       
def konva_dev_prop(request):
    floorplan_id = request.GET.get('floorplan_id')
    floorplan_devices = KonvaFloorPlans.objects.get(id = floorplan_id).coordinates["children"]
    device_status = []
    #getEventLatest()
    
    #reader_fault = EventType.objects.filter(event_source = 'Reader', event_category_id_id = 3).values_list('event_code', flat = True)
    #input_fault = EventType.objects.filter(event_source = 'Input', event_category_id_id = 3).values_list('event_code', flat = True)
    #reader_alarm = EventType.objects.filter(event_source = 'Reader', event_category_id_id = 2).values_list('event_code', flat = True)
    #input_alarm = EventType.objects.filter(event_source = 'Input', event_category_id_id = 2).values_list('event_code', flat = True)
    #reader_restored = EventType.objects.filter(event_source = 'Reader', event_category_id_id = 5).values_list('event_code', flat = True)
    
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    send_byte_reader = [0x80, 0x07, 0x78, 0x53, 0x52] #Reader Status
    send_byte_input = [0x80, 0x07, 0x78, 0x53, 0x49] #Input Status
    send_byte_output = [0x80, 0x07, 0x78, 0x53, 0x4F] #Output Status
    
    send_byte_reader = calc_checksum(send_byte_reader)
    send_byte_input = calc_checksum(send_byte_input)
    send_byte_output = calc_checksum(send_byte_output)
    
    send_byte_reader = bytearray(send_byte_reader)
    send_byte_input = bytearray(send_byte_input)
    send_byte_output = bytearray(send_byte_output)
    
    try :          
        sock_udp.sendto(send_byte_reader, (UDPHOST, UDPPORT))
        recvdata_reader = recv_timeout(sock_udp)
        
        sock_udp.sendto(send_byte_input, (UDPHOST, UDPPORT))
        recvdata_input = recv_timeout(sock_udp)
        
        sock_udp.sendto(send_byte_output, (UDPHOST, UDPPORT))
        recvdata_output = recv_timeout(sock_udp)        
    except:
        recvdata_reader = None
        recvdata_input = None
        recvdata_output = None
        pass
    sock_udp.close() 
    
    for i in floorplan_devices:
        #if i["className"] == 'Image' and i["attrs"]["id"] != 'floorplanImage':
        if i["className"] == 'Image' and i["attrs"]["name"] == 'device':
            type = i["attrs"]["type"]
            deviceid = i["attrs"]["deviceid"]
            ori_status = i["attrs"]["status"]
            ori_active_alarm = i["attrs"]["active_alarm"]
            status = 'Normal'
            active_alarm = False
                   
            if type == "Reader":
                type_id = [1, 5]
                recvdata = recvdata_reader
            elif type == "Input":
                type_id = [2]
                recvdata = recvdata_input
            else:
                type_id = [3]
                recvdata = recvdata_output
     
            ### 1. get normal/isolate status:
            status = int.from_bytes(recvdata[(4+int(deviceid)):(4+int(deviceid))+1], 'big', signed=False)            
            if status & 0x80:
                status = 'Isolate'
            else:
                status = 'Normal'   

            ### 2. get status from event table:
            if status == 'Normal':
                if type == "Reader" or type == "Input":
                    #event = Event.objects.filter(devicetype__in = type_id, deviceid = deviceid).last() #get the latest status of device 
                    #event = latestevent_contains(deviceid, type_id)
                    #if event:
                        #alarm = Alarm.objects.filter(deviceid = event['deviceid'], devicetype = event['devicetype']).last() # get only latest and one alarm detail
                        #if event['eventid'] in list(alert_dict.keys()):
                            #if type == "Reader" and event['eventid'] in reader_restored:
                	            #if alert_dict[event['eventid']] in reader_fault:
                	                #status = 'Fault'
                	                #active_alarm = False
                	            #else:
                	                #status = 'Normal'
                	                #active_alarm = False
                        #elif event['eventid'] in list(alert_dict.values())+['03', '0F']:
                            #if type == "Reader" and event['eventid'] in reader_alarm:
                                #status = 'Alarm'
                                #active_alarm = True
                            #elif type == "Input" and event['eventid'] in input_alarm:
                                #status = 'Alarm'
                                #active_alarm = True
                        #else:
                            #if type == "Reader":
                                #if event['eventid'] in reader_fault:
                                    #status = 'Fault'
                                #elif event['eventid'] in reader_alarm:
                                    #status = 'Alarm'
                                #else:
                                #    status = 'Normal'
                            #else:
                            #    if event['eventid'] in input_fault:
                            #        status = 'Fault'
                            #   elif event['eventid'] in input_alarm:
                            #        status = 'Alarm'
                            #    else:
                            #        status = 'Normal'
                    alarm = Alarm.objects.filter(deviceid = deviceid, devicetype__in = type_id).last() # get only latest and one alarm detail
                    if alarm: # if event is still not been reset
                	    status = 'Alarm'
                	    if alarm.is_acknowledge: # if alarm is acknowledged by user
                	        active_alarm = False
                	    else:
                	        active_alarm = True
            #i["attrs"]["status"] = status
            #i["attrs"]["active_alarm"] = active_alarm

            new_status = {
                "id": i["attrs"]["id"],
                "type": type,
                "deviceid": deviceid,
                "status": status,
                "active_alarm": active_alarm
            }
            #if ori_status != status:
            #    device_status.append(new_status)        
            #elif status == 'Alarm' and ori_active_alarm != active_alarm:
            #    device_status.append(new_status)
            device_status.append(new_status)

    return JsonResponse(device_status, safe=False) 
    
def konva_dev_info(request):
    type = request.GET.get("devicetype")
    deviceid = request.GET.get("deviceid")
    dev_status = request.GET.get("status")
    active_alarm = request.GET.get("active_alarm")
    
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
        
    if type == "Reader":
        device = DeviceReaders.objects.get(pk = deviceid)
        type_id = [1, 5]     
        send_byte = [0x80, 0x07, 0x78, 0x53, 0x52] #Reader Status
    elif type == "Input":
        device = DeviceInputs.objects.get(pk = deviceid)
        type_id = [2]
        send_byte = [0x80, 0x07, 0x78, 0x53, 0x49] #Input Status
    elif type == "Output":
        device = DeviceOutputs.objects.get(pk = deviceid)
        type_id = [3]
        send_byte = [0x80, 0x07, 0x78, 0x53, 0x4F] #Output Status
    
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    try :          
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
        recvdata = recv_timeout(sock_udp)
        status = int.from_bytes(recvdata[(4 + int(deviceid)):(4 + int(deviceid))+1], 'big', signed=False)            
        if type == "Reader":
            device_mode = status & 0x07
            device_status = status & 0x78
        elif type == "Input":
            device_status = status & 0x2f 
            if status & 0x40:
                device_mode = 1  #'ARM'
            else:
                device_mode = 0  #'DISARM'
        else:
            if status & 0x40:
                device_status = 1  #"Activated"
            else:
                device_status = 0  #"Deactivated"
            device_mode = status & 0x2f
        
    except:
        print("error")
        pass
    
    acknowledge_enable = False
    reset_enable = False
    alarm_id = -1
    if dev_status == 'Alarm':
        alarm = Alarm.objects.filter(deviceid = deviceid, devicetype__in = type_id).last()    
        if alarm:
            if alarm.is_acknowledge == False:
                acknowledge_enable = True
                reset_enable = False
            elif alarm.is_acknowledge == True and alarm.is_restore == True:
                acknowledge_enable = False
                reset_enable = True
                
            alarm_id = alarm.id
            event = Event.objects.filter(pk = alarm.event_id).last()
            
            if alarm.is_restore == True:
                restore_code = list(alert_dict.keys())[list(alert_dict.values()).index(alarm.event_code)]
                event = Event.objects.filter(devicetype__in = type_id, deviceid = device.device_zone, eventid = restore_code, id__gt = alarm.event_id).last()
        else:
            dev_status = 'Normal'
            try:
                event = Event.objects.filter(devicetype__in = type_id, deviceid = device.device_zone).last()
            except:
                event = None    
    else:
        try:
            event = Event.objects.filter(devicetype__in = type_id, deviceid = device.device_zone).last()
        except:
            event = None
    img_path = "/media/icons/" + type + "/" + type + "-" + str(dev_status) +".svg"
         
    context = {
        "type": type,
        "device": device,
        "status": device_status,
        "mode": device_mode,
        "event": event,
        "img_path": img_path,
        "acknowledge_enable": acknowledge_enable,
        "reset_enable": reset_enable,
        "alarm_id": alarm_id,
        "dev_status": dev_status,
    }
    return render(request, "floorplan/konva_dev_prop.html", context)

def deviceTypeImage(status):
    switcher = {
        "Normal": "G",
        "Fault": "Y",
        "Alarm": "R",
        "Isolate": "B"
    }
    return switcher.get(status, lambda: "Bk")
        
@permission_required('monitoring.change_floorplans', raise_exception = True)
def konva_edit_floorplan(request, pk):
    floorplan = get_object_or_404(KonvaFloorPlans, pk = pk)
    title = "Replace Floor Plan"
    form = NewKonvaFloorplanForm(request.POST or None, request.FILES or None, instance = floorplan)
    old_obj = KonvaFloorPlans.objects.get(pk = floorplan.pk)
    
    #check if main floorplan already exists
    main_exists = False
    if old_obj.is_main == True:
        main_exists = False
    elif KonvaFloorPlans.objects.filter(is_main = True).exists():
        main_exists = True
    
    #print(main_exists)  
    if form.is_valid():
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)
        return redirect("monitoring:konva_import", pk = KonvaFloorPlans.objects.get(name = form.cleaned_data['name']).id)
    context = {
        "floorplan": floorplan,
        "title": title,
        "form": form, 
        "main_exists": main_exists
    }
    return render(request, "floorplan/floorplan_form.html", context)

@permission_required('monitoring.delete_floorplans', raise_exception = True)
def konva_del_floorplan(request, pk):
    floorplan = get_object_or_404(KonvaFloorPlans, pk = pk)
    floorplan.img_path.delete()
    floorplan.delete()
    log_deletion(request, floorplan)
    return redirect("monitoring:konva_import")
    
def eventtype_contains(type, event_id):
    if type == 5: # Card Event        
        eventsource = 'Card'
    elif type == 0: #Controller Tyep          
        eventsource = 'Controller'
    elif type == 1:  #Reader             
        eventsource = 'Reader' 
    elif type == 2:  #Input              
        eventsource = 'Input'  
    elif type == 3:  #Output     
        eventsource = 'Output' 
    else:   
        eventsource = 'Not in Event List'
    
    l_type = lambda x: x['event_source'] == eventsource
    l_event_id = lambda x: x['event_code'] == event_id
    l_test = lambda x: x['event_source'] == eventsource and x['event_code'] == event_id 
    
    #test = itertools.ifilter(lambda x: x['event_source'] == eventsource and x['event_code'] == event_id, event_type)
    
    for x in dev_event_type:
        #if l_type(x) and l_event_id(x):
        if l_test(x):
            #return x['event_category_id_id']
            return x
    return 1

def getEventLatest():
    global latest_eventid
    global latest_event  
    event=[]
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    send_byte = [0x80, 0x07, 0x78, 0x21, 0x00]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    try:        
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
        #print('Socket Error')
        recvdata = recv_timeout(sock_udp)
        command = recvdata[3]
        subcommand = recvdata[4]
        if command != 33 or subcommand != 1:
            return HttpResponse(status = 204)
        record_event = int.from_bytes(recvdata[5:5+4], 'big', signed=False)
        total_event = int.from_bytes(recvdata[9:9+4], 'big', signed=False) 
        if total_event: 
            latest_eventid = record_event          
            if total_event >= MAX_EVENT:
                if record_event >= MAX_DISPLAYEVENT:
                    event = Event.objects.filter(id__range = ((record_event-MAX_DISPLAYEVENT)+1, record_event)).values('eventid', 'deviceid', 'devicetype')[::-1]
                else:  
                    event = Event.objects.filter(id__range = (1, record_event)).values('eventid', 'deviceid', 'devicetype')[::-1]              
                    event_ext = Event.objects.order_by('-id').values('eventid', 'deviceid', 'devicetype')[:(MAX_DISPLAYEVENT-record_event)] 
                    event.extend(event_ext)
            else:    
                event = Event.objects.order_by('-id').values('eventid', 'deviceid', 'devicetype')[:MAX_DISPLAYEVENT]
        sock_udp.close()
    except:          
        sock_udp.close()

    latest_event = event
      

def latestevent_contains(deviceid, devicetype):
    if type == 5: # Card Event        
        eventsource = 'Card'
    elif type == 0: #Controller Tyep          
        eventsource = 'Controller'
    elif type == 1:  #Reader             
        eventsource = 'Reader' 
    elif type == 2:  #Input              
        eventsource = 'Input'  
    elif type == 3:  #Output     
        eventsource = 'Output' 
    else:   
        eventsource = 'Not in Event List'
     
    l_event = lambda x: x['deviceid'] == deviceid and x['devicetype'] in devicetype
    for x in latest_event:
        if l_event(x):
            return x
    return None

@permission_required('monitoring.change_floorplans', raise_exception = True)   
def konva_edit_sector(request, pk):
    title = "Edit Sector"
    form = KonvaFloorplanSectorForm(request.POST or None)
    context = {
        "title": title,
        "curr_floorplanid": pk,
        "form": form,
        
    }
    print(form)
    if request.method == 'POST':
        if form.is_valid():
            sector_data = form.cleaned_data
            data = {'floorplanid': sector_data['floorplan_id']}
           
            #return HttpResponse(status = 204)
            return JsonResponse(data)
            
    return render(request, "floorplan/konva_sector_form.html", context)
    
def konva_add_command(request):
    title = "New Command Button"
    form = KonvaFloorplanCommandForm(request.POST or None)
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204) 
    
    context = {
        "title": title,
        "form": form,
    }
     
    if request.method == 'POST':
        if form.is_valid():
            dev_data = form.cleaned_data
            return HttpResponse(status = 204)
            
    return render(request, "floorplan/konva_command_form.html", context)
#endregion

#scheduler region
# need to stop run on dashboard
def run_alarm_update():
    try:
    #    threading.Timer(3.0, run_alarm_update).start()
    #    scheduler_alert_update()
    #    #print("Doing stuff8...!!")
        t = threading.Timer(3.0, run_alarm_update)
        t.daemon = True
        t.start()
        scheduler_alert_update()
    except Exception as e:
        print('run_alarm_update ERROR::')
        print(e)
        pass


# run_alarm_update() #calling this function degrades webserver performance over time and eventually hang the system

