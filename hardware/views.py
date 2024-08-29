# Create your views here.
from django.contrib.auth.decorators import permission_required
from django.http import JsonResponse, HttpResponse 
from django.shortcuts import get_object_or_404, render, redirect
from django.utils.safestring import mark_safe
from django.contrib import messages
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt

#from datetime import datetime
from os import system
from psycopg2._json import json
import socket, subprocess, time
from time import strftime, gmtime, localtime, ctime

#from .forms import OutputsForm, InputsForm, ReadersForm, ArmReaderForm, ArmInputForm, ArmOutputForm, GroupsForm, LiftOutputForm, EventActionForm
from .forms import GroupsForm, LiftOutputForm, EventActionForm, CardFormatForm, InputEventActionForm, ReaderEventActionForm, FireGroupsForm, FirmwareForm, ImportConfigurationForm, ReaderScriptForm, InputScriptForm
from .models import DeviceInputs, DeviceInputsAction, DeviceOutputs, DeviceReaders, DeviceReadersAction, ControllerGroups, LiftControllerOutputs, EventAction, CardFormat, ModuleConfig, R385config, R385Function, R385Default, Firmware
from monitoring.models import FloorPlans
from monitoring.views import recv_timeout, calc_checksum, split_device_zone
from report.audit_log import log_addition, log_change, log_deletion, controller_log, backup_log, restore_log
from setting.models import AccessSchedules
from hardware.forms.lift_output_form import EditLiftOutputForm 
from setting.settings import settings_write, settings_read
from django.db.models import Q
from cardholder.models import MlgSettings, Mlg
from django.forms.models import modelformset_factory
#from wsgiref.util import FileWrapper
from configparser import ConfigParser

import json
import os
import operator
import urllib
import ast
import time
#import ntplib
import timeit


#BOARD_READER = 16
#BOARD_INPUT = 24
#BOARD_OUTPUT = 12

UDPHOST = 'localhost'
UDPPORT = 50001

DEVICEGROUP_FILE_NAME  = "/root/settings/devicegroup.bin"
DEVICEGROUP_MAX_SUM    = 54
DEVICEGROUP_INFO_BYTES = 58
ACTION_FILE_NAME  = "/root/settings/action.bin"
ACTION_MAX_SUM    = 50 
ACTION_INFO_BYTES = 6
ACCESSLIMIT_FILE_NAME  = "/root/settings/accessLimit.bin"
ACCESSLIMIT_MAX_SUM    = 64
ACCESSLIMIT_INFO_BYTES = 8
LIFTASSIGNMENT_FILE_NAME = "/root/settings/liftReaderOutputAssignment.bin"
LIFTASSIGNMENT_INFO_BYTES = (176 + 8)
MASTERBOARDTYPE_FILE_NAME = "/root/settings/masterboardType.bin"

FILE_UpgradeFlag       = "/root/upload/UpgradePending"
FILE_P900Master        = "/root/upload/p900master.zip"
FILE_P900MasterMD5     = "/root/upload/p900master.zip.md5"
FILE_P900Webserver     = "/root/upload/p900webserver.zip"
FILE_P900WebserverMD5  = "/root/upload/p900webserver.zip.md5"

FILE_SYSTEM_CONFIG = "/root/systemConfig.ini"

#REMOTE_SERVER = "one.one.one.one"
#def is_connected(hostname):
#    def _is_connected():
#        try:
#            host = socket.gethostbyname(hostname)
#            s = socket.create_connection((host, 80), 2)
#            s.close()
#            return True
#        except:
#            pass
#        return False
#    return _is_connected

#timeit is_connected(REMOTE_SERVER)
 
#t = timeit.Timer(stmt="is_connected(REMOTE_SERVER)")
#print("GET TIME")
#print(t.timeit(5))


def icon_index(request):
    return render(request, "icon/index.html")


#region Cardformat
@permission_required('hardware.view_cardformat', raise_exception = True)
def cardformat_index(request):
    cardformat = CardFormat.objects.order_by('card_format_id')
    context = {
        'cardformat': cardformat,
    }
    return render(request, "cardformat/index.html", context)


def select_cardformat(request, pk):
    checked_format = request.POST.get('checked_format')
    #print(checked_format)
    if checked_format == "true":
        CardFormat.objects.filter(pk = pk).update(is_selected = True)
    else:
        CardFormat.objects.filter(pk = pk).update(is_selected = False)
    #TO_DO: Record audit log
    return HttpResponse(status = 204)


def edit_cardformat(request, pk):
    cardformat = get_object_or_404(CardFormat, pk = pk)
    title = "Edit %s card format" %cardformat.description
    index_temp = "cardformat/index.html"
    form = CardFormatForm(request.POST or None, instance = cardformat)
    if form.is_valid():
        old_obj = CardFormat.objects.get(pk=cardformat.pk)
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)
        return redirect('hardware:cardformat_index')
    context = {
        'title': title,
        'form': form,
        'index_temp': index_temp,
    }
    return render(request, "form.html", context)

#endregion


#region Output

@permission_required('hardware.view_deviceoutputs', raise_exception = True)
def output_index(request):
    # Convert QuerySet to list to allow appending
    board_config = list(DeviceOutputs.objects.filter(is_active = True).order_by('id'))
    outputs = []

    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status=204)

    send_byte = [0x80, 0x07, 0x78, 0x53, 0x4F]  # Output Status
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)

    try:
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
        recvdata = recv_timeout(sock_udp)
        command = chr(recvdata[3])
        subcommand = chr(recvdata[4])
        if command != 'S' or subcommand != 'O':
            return HttpResponse(status=204)
        modules = request.session.get('modules', [])
        for module in modules:
            if module['address'] == 136:
                if module['model_no'] == "P920":
                    for i in range(8):
                        board_config.append(DeviceOutputs(
                            id=97 + i,
                            name=f"Output {97 + i}",
                            device_zone=97 + i,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(32):
                        board_config.append(DeviceOutputs(
                            id=97 + i,
                            name=f"Output {97 + i}",
                            device_zone=97 + i,
                            is_active=True,
                        ))
            if module['address'] == 137:
                if module['model_no'] == "P920":
                    for i in range(8):
                        board_config.append(DeviceOutputs(
                            id=129 + i,
                            name=f"Output {129 + i}",
                            device_zone=129 + i,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(32):
                        board_config.append(DeviceOutputs(
                            id=129 + i,
                            name=f"Output {129 + i}",
                            device_zone=129 + i,
                            is_active=True,
                        ))
            if module['address'] == 138:
                if module['model_no'] == "P920":
                    for i in range(8):
                        board_config.append(DeviceOutputs(
                            id=161 + i,
                            name=f"Output {161 + i}",
                            device_zone=161 + i,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(32):
                        board_config.append(DeviceOutputs(
                            id=161 + i,
                            name=f"Output {161 + i}",
                            device_zone=161 + i,
                            is_active=True,
                        ))
            if module['address'] == 139:
                if module['model_no'] == "P920":
                    for i in range(8):
                        board_config.append(DeviceOutputs(
                            id=193 + i,
                            name=f"Output {193 + i}",
                            device_zone=193 + i,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(32):
                        board_config.append(DeviceOutputs(
                            id=193 + i,
                            name=f"Output {193 + i}",
                            device_zone=193 + i,
                            is_active=True,
                        ))
            if module['address'] == 140:
                if module['model_no'] == "P920":
                    for i in range(8):
                        board_config.append(DeviceOutputs(
                            id=225 + i,
                            name=f"Output {225 + i}",
                            device_zone=225 + i,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(32):
                        board_config.append(DeviceOutputs(
                            id=225 + i,
                            name=f"Output {225 + i}",
                            device_zone=225 + i,
                            is_active=True,
                        ))
            if module['address'] == 141:
                if module['model_no'] == "P920":
                    for i in range(8):
                        board_config.append(DeviceOutputs(
                            id=257 + i,
                            name=f"Output {257 + i}",
                            device_zone=257 + i,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(32):
                        board_config.append(DeviceOutputs(
                            id=257 + i,
                            name=f"Output {257 + i}",
                            device_zone=257 + i,
                            is_active=True,
                        ))
            if module['address'] == 142:
                if module['model_no'] == "P920":
                    for i in range(8):
                        board_config.append(DeviceOutputs(
                            id=289 + i,
                            name=f"Output {289 + i}",
                            device_zone=289 + i,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(32):
                        board_config.append(DeviceOutputs(
                            id=289 + i,
                            name=f"Output {289 + i}",
                            device_zone=289 + i,
                            is_active=True,
                        ))
            if module['address'] == 143:
                if module['model_no'] == "P920":
                    for i in range(8):
                        board_config.append(DeviceOutputs(
                            id=321 + i,
                            name=f"Output {321 + i}",
                            device_zone=321 + i,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(32):
                        board_config.append(DeviceOutputs(
                            id=321 + i,
                            name=f"Output {321 + i}",
                            device_zone=321 + i,
                            is_active=True,
                        ))
        for i in board_config:
            status = int.from_bytes(recvdata[(4+i.device_zone):(4+i.device_zone)+1], 'big', signed=False)
            output_mode = status & 0x2f
            output_status = 1 if status & 0x40 else 0
            output_isolate = 'Isolate' if status & 0x80 else 'Normal'
            output_dict =  {'id':i.device_zone,'name':i.name,'output_status':output_status,'output_mode':output_mode,'device_zone':i.device_zone,'output_isolate':output_isolate}
            outputs.append(output_dict)
        
        print("Outputs:", outputs)
    except Exception as e:
        print('Error:', str(e))
        pass
    
    context = {
        'outputs': outputs,
    }
    sock_udp.close()
    return render(request, "output/index.html", context)


@permission_required('hardware.change_deviceoutputs', raise_exception = True)
def edit_output(request, pk):
    print('EDIT OUTPUT')
    device_output = {}
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    dev_no = int(pk)
    device_zone_high_byte, device_zone_low_byte = split_device_zone(dev_no)
    send_byte = [0x80, 0x09, 0x78, 0x45, 0x4F, device_zone_high_byte, device_zone_low_byte]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
     
    try :          
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
        recvdata = recv_timeout(sock_udp) 
        sock_udp.close()
        command = chr(recvdata[3])
        subcommand = chr(recvdata[4])
        if command != 'E' or subcommand != 'O':
            return HttpResponse(status = 204)
        name = DeviceOutputs.objects.get(id = pk).name 
        device_output = {'output'+str(1):name}
        tmp_dict = {'output'+str(2):dev_no}
        device_output.update(tmp_dict)
        
        for i in range(3,8):
            data = int.from_bytes(recvdata[(2+i):(2+i)+1], 'big', signed=False)
            tmp_dict= {'output'+str(i):data}
            device_output.update(tmp_dict)

        schedule = AccessSchedules.objects.exclude(name = '').order_by('id')
        context = {
            "device_output": device_output,
            "items": schedule,
            "timerange":range(256),        
        }  
        return render(request, "output/outputs_form.html", context)  
    except:
        sock_udp.close()
        return HttpResponse(status = 204)


def update_output(request):
    print('UPDATE OUTPUT')
    update_data = request.POST.getlist('update_list[]') 
    
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)

    for i in range(1,len(update_data)):
        update_data[i]=int(update_data[i])
    output_obj = DeviceOutputs.objects.filter(pk = update_data[1]).update(name = update_data[0])
    #send_byte = [0x80, 0x0E, 0x78, 0x55, 0x4F, update_data[1], update_data[2],
    #            update_data[3], update_data[4], update_data[5],update_data[6]]
    outputid_msb, outputid_lsb = split_device_zone(update_data[1])
    send_byte = [0x80, 0x0C, 0x64, outputid_msb, outputid_lsb, update_data[4], update_data[3], update_data[5],
    update_data[6], update_data[2]]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    controller_log(request, output_obj)    
    
    try :          
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))       
    except:
        pass
    sock_udp.close()
    return HttpResponse(status = 204) 


@permission_required('hardware.change_deviceoutputs', raise_exception = True)
def arm_output(request, pk):
    online_ctrl = request.POST.get('online_ctrl')
    dev_no = int(pk)
    device_zone_high_byte, device_zone_low_byte = split_device_zone(dev_no)
    if online_ctrl == 'Activated':
        dev_status = 1
    else:
        dev_status = 0

    send_byte = [0x80, 0x0A, 0x78, 0x41, 0x4F, device_zone_high_byte, device_zone_low_byte, dev_status]
                
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    controller_log(request, DeviceOutputs.objects.get(pk = pk))

    try :          
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))

        output_status = [0x80, 0x07, 0x78, 0x53, 0x4F] #Output Status
        output_status = calc_checksum(output_status)
        output_status = bytearray(output_status)
        sock_udp.sendto(output_status, (UDPHOST, UDPPORT))         
        recvdata = recv_timeout(sock_udp)
        status = int.from_bytes(recvdata[(4+int(pk)):(4+int(pk))+1], 'big', signed=False)
        if status & 0x40:
            output_status = 1
        else:
            output_status = 0

        sock_udp.close()
    except:
        output_status = 0

    return HttpResponse(json.dumps(output_status), content_type = "application/json")


@permission_required('hardware.change_deviceoutputs', raise_exception = True)
def output_status(request, pk):
    
    try:          
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        output_status = [0x80, 0x07, 0x78, 0x53, 0x4F] #Output Status
        output_status = calc_checksum(output_status)
        output_status = bytearray(output_status)
        sock_udp.sendto(output_status, (UDPHOST, UDPPORT))         
        recvdata = recv_timeout(sock_udp)
        status = int.from_bytes(recvdata[(4+int(pk)):(4+int(pk))+1], 'big', signed=False)
        if status & 0x40:
            output_status = 1
        else:
            output_status = 0

        sock_udp.close()
    except:
        output_status = 0

    return HttpResponse(json.dumps(output_status), content_type = "application/json")


#region unused code

#@permission_required('hardware.change_deviceoutputs', raise_exception = True)
#def edit_output(request, pk):
#    title = "Edit Output"
#    device_output = get_object_or_404(DeviceOutputs, pk = pk)
#    form = OutputsForm(request.POST or None, instance = device_output)
#    if form.is_valid():
#        old_obj = DeviceOutputs.objects.get(pk=device_output.pk)
#        new_obj = form.save()
#        log_change(request, form, old_obj, new_obj)
#        for i in FloorPlans.objects.all():
#            node = i.coordinates["nodeDataArray"]
#            new_node = []
#            for n in node:
#                if n["key"] == "Output:" + str(pk):
#                    n["status"] = device_output.get_is_isolate_display()
#                new_node.append(n)
#            i.coordinates = { "class": "go.GraphLinksModel", "nodeDataArray": new_node, "linkDataArray": [  ]}
#            i.save()
#        return redirect('hardware:controller_index')
#    context = {
#        "device_output": device_output,
#        "title": title,
#        "form": form,
#    }
#    return render(request, "controller/outputs_form.html", context)

#endregion

#endregion


#region Input

#@permission_required('hardware.change_deviceinputs', raise_exception = True)
#def edit_input(request, pk):
#    title = "Edit Input"
#    device_input = get_object_or_404(DeviceInputs, pk = pk)
#    form = InputsForm(request.POST or None, instance = device_input)
#    if form.is_valid():
#        old_obj = DeviceInputs.objects.get(pk=device_input.pk)
#        new_obj = form.save()
#        log_change(request, form, old_obj, new_obj)
#        for i in FloorPlans.objects.all():
#            node = i.coordinates["nodeDataArray"]
#            new_node = []
#            for n in node:
#                if n["key"] == "Input:" + str(pk):
#                    n["status"] = device_input.get_is_isolate_display()
#                new_node.append(n)
#            i.coordinates = { "class": "go.GraphLinksModel", "nodeDataArray": new_node, "linkDataArray": [  ]}
#            i.save()
#        return redirect('hardware:controller_index')
#    context = {
#        "device_input": device_input,
#        "title": title,
#        "form": form,
#    }
#    return render(request, "controller/inputs_form.html", context)


@permission_required('hardware.view_deviceinputs', raise_exception = True)
def input_index(request):
    board_config = list(DeviceInputs.objects.filter(is_active = True).order_by('id'))
    inputs = [] 
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
       
    send_byte = [0x80, 0x07, 0x78, 0x53, 0x49] #Input Status
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
     
    try :         
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
        recvdata = recv_timeout(sock_udp)
        command = chr(recvdata[3])
        subcommand = chr(recvdata[4])
       
        if command != 'S' or subcommand != 'I':
            return HttpResponse(status = 204)
        modules = request.session.get('modules', [])
        for module in modules:
            if module['address'] == 136:
                if module['model_no'] == "P920":
                    for i in range(32):
                        board_config.append(DeviceInputs(
                            id=193 + i,
                            name=f"Input {193 + i}",
                            device_zone=193 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(8):
                        board_config.append(DeviceInputs(
                            id=193 + i,
                            name=f"Input {193 + i}",
                            device_zone=193 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
            if module['address'] == 137:
                if module['model_no'] == "P920":
                    for i in range(32):
                        board_config.append(DeviceInputs(
                            id=225 + i,
                            name=f"Input {225 + i}",
                            device_zone=225 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(8):
                        board_config.append(DeviceInputs(
                            id=225 + i,
                            name=f"Input {225 + i}",
                            device_zone=225 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
            if module['address'] == 138:
                if module['model_no'] == "P920":
                    for i in range(32):
                        board_config.append(DeviceInputs(
                            id=257 + i,
                            name=f"Input {257 + i}",
                            device_zone=257 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(8):
                        board_config.append(DeviceInputs(
                            id=257 + i,
                            name=f"Input {257 + i}",
                            device_zone=257 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
            if module['address'] == 139:
                if module['model_no'] == "P920":
                    for i in range(32):
                        board_config.append(DeviceInputs(
                            id=289 + i,
                            name=f"Input {289 + i}",
                            device_zone=289 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(8):
                        board_config.append(DeviceInputs(
                            id=289 + i,
                            name=f"Input {289 + i}",
                            device_zone=289 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
            if module['address'] == 140:
                if module['model_no'] == "P920":
                    for i in range(32):
                        board_config.append(DeviceInputs(
                            id=321 + i,
                            name=f"Input {321 + i}",
                            device_zone=321 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(8):
                        board_config.append(DeviceInputs(
                            id=321 + i,
                            name=f"Input {321 + i}",
                            device_zone=321 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
            if module['address'] == 141:
                if module['model_no'] == "P920":
                    for i in range(32):
                        board_config.append(DeviceInputs(
                            id=353 + i,
                            name=f"Input {353 + i}",
                            device_zone=353 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(8):
                        board_config.append(DeviceInputs(
                            id=353 + i,
                            name=f"Input {353 + i}",
                            device_zone=353 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
            if module['address'] == 142:
                if module['model_no'] == "P920":
                    for i in range(32):
                        board_config.append(DeviceInputs(
                            id=385 + i,
                            name=f"Input {385 + i}",
                            device_zone=385 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(8):
                        board_config.append(DeviceInputs(
                            id=385 + i,
                            name=f"Input {385 + i}",
                            device_zone=385 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
            if module['address'] == 143:
                if module['model_no'] == "P920":
                    for i in range(32):
                        board_config.append(DeviceInputs(
                            id=417 + i,
                            name=f"Input {417 + i}",
                            device_zone=417 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
                elif module['model_no'] == "P930":
                    for i in range(8):
                        board_config.append(DeviceInputs(
                            id=417 + i,
                            name=f"Input {417 + i}",
                            device_zone=417 + i,
                            alarm_eventact=1,
                            restore_eventact=1,
                            fault_eventact=1,
                            global_alarm_eventact=1,
                            global_restore_eventact=1,
                            global_fault_eventact=1,
                            is_active=True,
                        ))
        for i in board_config:
            status = int.from_bytes(recvdata[(4+i.device_zone):(4+i.device_zone)+1], 'big', signed=False) 
            input_status = status & 0x2f 
            input_mode = 'ARM' if status & 0x40 else 'DISARM'
            input_isolate = 'Isolate' if status & 0x80 else 'Normal'
            
            input_dict =  {'id':i.device_zone,'name':i.name,'input_status':input_status,'input_mode':input_mode,'device_zone':i.device_zone,'input_isolate':input_isolate}
            inputs.append(input_dict)
        
        print("Inputs:", inputs)
    except Exception as e:
        print('Error:', str(e))
        pass
      
    context = {
        'inputs': inputs,      
    } 
      
    sock_udp.close()
    return render(request, "input/index.html", context)


@permission_required('hardware.view_deviceinputs', raise_exception = True)
def edit_input(request, pk):    
    device_data = {}
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    dev_no = int(pk)
    device_zone_high_byte, device_zone_low_byte = split_device_zone(dev_no)
    send_byte = [0x80, 0x09, 0x78, 0x45, 0x49, device_zone_high_byte, device_zone_low_byte]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
     
    try :          
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
        recvdata = recv_timeout(sock_udp) 
        sock_udp.close()
        command = chr(recvdata[3])
        subcommand = chr(recvdata[4])
        if command != 'E' or subcommand != 'I':
            return HttpResponse(status = 204)
        name = DeviceInputs.objects.get(id = pk).name 
        device_data = {'value'+str(1):name}
        tmp_dict = {'value'+str(2):dev_no}
        device_data.update(tmp_dict)
      
        for i in range(3,16):           
            data = int.from_bytes(recvdata[(2+i):(2+i)+1], 'big', signed=False)
            tmp_dict= {'value'+str(i):data}
            device_data.update(tmp_dict)      
        
        #alarm_act = device_data['value12'] if device_data['value9'] else 0
        #restore_act = device_data['value13'] if device_data['value10'] else 0
        #fault_act = device_data['value14'] if device_data['value11'] else 0
        
        alarm_act = device_data['value13'] if device_data['value9'] else 0
        restore_act = device_data['value14'] if device_data['value10'] else 0
        fault_act = device_data['value15'] if device_data['value11'] else 0
        #DeviceInputs.objects.filter(device_zone=int(pk)).update(alarm_eventact = alarm_act, restore_eventact = restore_act, fault_eventact = fault_act)

        schedule = AccessSchedules.objects.exclude(name = '').order_by('id')
        form = InputEventActionForm(request.POST or None, instance = get_object_or_404(DeviceInputs, pk = pk))
        try:
            form_action = InputScriptForm(request.POST or None, instance = get_object_or_404(DeviceInputsAction, input_id_id = pk))
        except Exception as e:
            print(e)
            form_action = InputScriptForm(request.POST or None, initial = {'alarm_action':0, 'restore_action':0, 'fault_action':0})
        
        context = {
            "device_data": device_data,
            "items": schedule,
            "timerange":range(256),
            "form": form,
            "form_action": form_action
        }
        return render(request, "input/inputs_form.html", context)
    except Exception as e:
        print(e)
        sock_udp.close()
        return HttpResponse(status = 204)

def update_input(request):
    update_data = request.POST.getlist('update_list[]') 
    
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    #print(update_data)
    for i in range(1,len(update_data)):
        datatemp = update_data[i]
        if datatemp == '':
            datatemp = 0
        #update_data[i]=int(update_data[i])
        update_data[i]=int(datatemp)
    input_obj = DeviceInputs.objects.filter(pk = update_data[1]).update(name = update_data[0])
    device_zone_high_byte, device_zone_low_byte = split_device_zone(update_data[1])
    send_byte = [0x80, 0x11, 0x78, 0x55, 0x49, device_zone_high_byte, device_zone_low_byte, update_data[2],
                update_data[3], update_data[4], update_data[5],update_data[6],update_data[7],update_data[8],update_data[9]]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    controller_log(request, input_obj)
    try:
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))       
    except:
        pass
    sock_udp.close()
    return HttpResponse(status = 204)


@permission_required('hardware.change_deviceinputs', raise_exception = True)
def arm_input(request, pk):
    online_ctrl = request.POST.get('online_ctrl')
    dev_no = int(pk)
    device_zone_high_byte, device_zone_low_byte = split_device_zone(dev_no)
    if online_ctrl == 'ARM':
        dev_status = 1
    elif online_ctrl == 'DISARM':
        dev_status = 2
    else:
        dev_status = 0
    
    send_byte = [0x80, 0x0A, 0x78, 0x41, 0x49, device_zone_high_byte, device_zone_low_byte, dev_status]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    controller_log(request, DeviceInputs.objects.get(pk = pk))
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
        
        #################################################################################
        #input_mode = [0x80, 0x07, 0x78, 0x53, 0x49] #Input Status
        #input_mode = calc_checksum(input_mode)
        #input_mode = bytearray(input_mode)
        #sock_udp.sendto(input_mode, (UDPHOST, UDPPORT))         
        #recvdata = recv_timeout(sock_udp)
        #status = int.from_bytes(recvdata[(4+int(pk)):(4+int(pk))+1], 'big', signed=False)
        #if status & 0x40:
        #    input_mode = 'ARM'
        #else:
        #    input_mode = 'DISARM'
        ###################################################################################
        sock_udp.close()
    except:
        #input_mode = ''
        pass
    
    #return HttpResponse(json.dumps(input_mode), content_type = "application/json")
    return HttpResponse(json.dumps(online_ctrl), content_type = "application/json")

#endregion


#region Reader

#@permission_required('hardware.change_devicereaders', raise_exception = True)
#def edit_reader(request, pk):
#    title = "Edit Reader"
#    index_temp = "controller/index.html"
#    device_reader = get_object_or_404(DeviceReaders, pk = pk)
#    form = ReadersForm(request.POST or None, instance = device_reader)
##    form.reader_update = 2
#    if form.is_valid():
#        old_obj = DeviceReaders.objects.get(pk=device_reader.pk)
#        new_obj = form.save()
#        log_change(request, form, old_obj, new_obj)
#        for i in FloorPlans.objects.all():
#            node = i.coordinates["nodeDataArray"]
#            new_node = []
#            for n in node:
#                if n["key"] == "Reader:" + str(pk):
#                    n["status"] = device_reader.get_is_isolate_display()
#                new_node.append(n)
#            i.coordinates = { "class": "go.GraphLinksModel", "nodeDataArray": new_node, "linkDataArray": [  ]}
#            i.save()
#        return redirect('hardware:controller_index')
#    context = {
#        "device_reader": device_reader,
#        "title": title,
#        "form": form,
#        "index_temp": index_temp,
#    }
#    return render(request, "controller/readers_form.html", context)


@permission_required('hardware.view_devicereaders', raise_exception = True)
def reader_index(request):
    board_config = DeviceReaders.objects.filter(is_active = True).order_by('id')
    readers=[]
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    send_byte = [0x80, 0x07, 0x78, 0x53, 0x52] #Reader Status
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    try:          
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
        recvdata = recv_timeout(sock_udp) 
        command = chr(recvdata[3])
        subcommand = chr(recvdata[4])
        if command != 'S' or subcommand != 'R':
            return HttpResponse(status = 204)
        #for i in range(1,BOARD_READER+1):
        #    name = DeviceReaders.objects.get(id = i).name 
        #    status = int.from_bytes(recvdata[(4+i):(4+i)+1], 'big', signed=False)
        #for i in board_config['readers']:
        for i in board_config:
            name = i.name
            status = int.from_bytes(recvdata[(4+i.device_zone):(4+i.device_zone)+1], 'big', signed=False)            
            reader_mode = status & 0x07
            reader_status = status & 0x78 
            
            if status & 0x80:
                reader_isolate = 'Isolate'
            else:
                reader_isolate = 'Normal'                               
            #rdr_dict =  {'id':i,'name':name,'reader_status':reader_status,'reader_mode':reader_mode,'device_zone':i,'reader_isolate':reader_isolate}
            rdr_dict =  {'id':i.device_zone,'name':i.name,'reader_status':reader_status,'reader_mode':reader_mode,'device_zone':i.device_zone,'reader_isolate':reader_isolate}
            readers.append(rdr_dict)
    except:
        pass
             
    context = {       
        'readers': readers,      
    }   
    sock_udp.close()
    return render(request, "reader/index.html", context)


@permission_required('hardware.view_devicereaders', raise_exception = True)
def edit_reader(request, pk):
    device_data = {}
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    dev_no = int(pk)
    device_zone_high_byte, device_zone_low_byte = split_device_zone(dev_no)
    send_byte = [0x80, 0x09, 0x78, 0x45, 0x52, device_zone_high_byte, device_zone_low_byte]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    try :          
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
        recvdata = recv_timeout(sock_udp) 
        sock_udp.close()
        command = chr(recvdata[3])
        subcommand = chr(recvdata[4])
        if command != 'E' or subcommand != 'R':
            return HttpResponse(status = 204)
        
        #board_config = readControllerType()
        name = DeviceReaders.objects.get(id = pk).name 
        device_data = {'value'+str(1):name}
        tmp_dict = {'value'+str(2):dev_no}
        device_data.update(tmp_dict)
       
        for i in range(3,21):
            data = int.from_bytes(recvdata[(2+i):(2+i)+1], 'big', signed=False)                        
            tmp_dict= {'value'+str(i):data}  
            device_data.update(tmp_dict) 
             
        data = int.from_bytes(recvdata[23:25], 'big', signed=False)  
        tmp_dict= {'value'+str(21):data}  
        device_data.update(tmp_dict)   
        
        maxPinRetry = 3
        maxAccessDeniedBefReaderLock = 3
        secondsReaderLock = 30
        maximumInvalidPinBefCardIsolate = 3
        maximumAccessDeniedBefCardIsolate = 3
        data_rd = getAccessLimit(dev_no - 1)
        
        if data_rd != "":
            maxPinRetry = int(data_rd[0])
            maxAccessDeniedBefReaderLock  = int(data_rd[1])
            secondsReaderLock = int.from_bytes(data_rd[2:4], byteorder='little')
            maximumInvalidPinBefCardIsolate = int(data_rd[4])
            maximumAccessDeniedBefCardIsolate = int(data_rd[5])
            
        device_data.update({'value27':maxPinRetry})
        device_data.update({'value28':maxAccessDeniedBefReaderLock})
        device_data.update({'value29':secondsReaderLock})
        device_data.update({'value29_1':int(secondsReaderLock//60)})
        device_data.update({'value29_2':int(secondsReaderLock%60)})
        device_data.update({'value30':maximumInvalidPinBefCardIsolate})
        device_data.update({'value31':maximumAccessDeniedBefCardIsolate})
        
        #print(device_data)
        schedule = AccessSchedules.objects.exclude(name = '').order_by('id')
        inputs = DeviceInputs.objects.filter(is_active = True).order_by('id')
        outputs = DeviceOutputs.objects.filter(is_active = True).order_by('id')
        form = ReaderEventActionForm(request.POST or None, instance = get_object_or_404(DeviceReaders, pk = pk))
        
        # script:
        try:    
            form_action = ReaderScriptForm(request.POST or None, instance = get_object_or_404(DeviceReadersAction, reader_id_id = pk))
        except:
            form_action = ReaderScriptForm(request.POST or None, initial = {'grant_action':0, 'deny_action':0, 'guard_tour_action':0, 'engineer_action':0, 'vip_action':0, 'management_action':0, 'dotl_action':0, 'door_force_action':0, 'dotl_restore_action':0, 'force_open_restore_action':0})
        
        # check if reader type is osdp, if no hide value27~31
        reader_type = readReaderType()
        
        context = {
            "device_data": device_data,
            "items": schedule,
            "inputs": inputs,
            "outputs": outputs,
            "timerange":range(256), 
            "pinrange": range(6),
            "maxrange": range(1,11),   
            "minuterange": range(0,61),
            "secrange": range(0,60),
            "reader_type": reader_type,   
            "form": form, 
            "form_action": form_action
        }  
        return render(request, "reader/readers_form.html", context)
    except Exception as e:
        print(e)
        sock_udp.close()
        return HttpResponse(status = 204)


def update_reader(request):
    update_data = request.POST.getlist('update_list[]') 
    access_limit = request.POST.getlist('access_limit[]')
    
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)

    for i in range(1,len(update_data)):
        update_data[i]=int(update_data[i])   
        
    apbresettime_lsb = update_data[20] & 0xFF
    update_data[20] >>= 8
    apbresettime_msb = update_data[20] & 0xFF
    
    reader_obj = DeviceReaders.objects.filter(pk = update_data[1]).update(name = update_data[0])
    device_zone_high_byte, device_zone_low_byte = split_device_zone(update_data[1])
    send_byte = [0x80, 0x1D, 0x78, 0x55, 0x52, device_zone_high_byte, device_zone_low_byte, update_data[2],update_data[3], update_data[4],
                 update_data[5],update_data[6], update_data[7],update_data[8], update_data[9],update_data[10],
                 update_data[11],update_data[12], update_data[13],update_data[14], update_data[15],update_data[16],
                 update_data[17],update_data[18], update_data[19], apbresettime_msb, apbresettime_lsb]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    controller_log(request, reader_obj)
    try :          
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))       
        #write into bin file:
        data_wr = bytearray(ACCESSLIMIT_INFO_BYTES)
        data_wr[0] = int(access_limit[0])
        data_wr[1] = int(access_limit[1])
        data_wr[2:4] = int(access_limit[2]).to_bytes(2, byteorder='little')
        data_wr[4] = int(access_limit[3])
        data_wr[5] = int(access_limit[4])
        data_wr[6] = 0
        data_wr[7] = 0
        setAccessLimit(update_data[1] - 1, data_wr)
        #message = 'Configuration saved.'
        success = True
    except:
        #message = ''
        success = False
        pass
    
    sock_udp.close()
    #messages.info(request, message)
    
    #return HttpResponse(status = 204)
    return JsonResponse(success, safe=False)


@permission_required('hardware.change_devicereaders', raise_exception = True)
def arm_reader(request, pk):
    online_ctrl = request.POST.get('online_ctrl')   
    dev_no = int(pk)
    device_zone_high_byte, device_zone_low_byte = split_device_zone(dev_no)
    if online_ctrl == 'UNLOCK':
        dev_status = 0x31
    elif online_ctrl == 'LOCK':
        dev_status = 0x32
    elif online_ctrl == 'ARM':
        dev_status = 0x33
    elif online_ctrl == 'Access Granted':
        dev_status = 0x34
    elif online_ctrl == 'DISARM':
        dev_status = 0x35
    else:
        dev_status = 0

    send_byte = [0x80, 0x0A, 0x78, 0x41, 0x52, device_zone_high_byte, device_zone_low_byte, dev_status]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    controller_log(request, DeviceReaders.objects.get(device_zone = dev_no))
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
        sock_udp.close()
    except:
        online_ctrl = ''

    ##################################################
    #sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    #reader_status = [0x80, 0x07, 0x78, 0x53, 0x52] #Reader Status
    #reader_status = calc_checksum(reader_status)
    #reader_status = bytearray(reader_status)
    
    #sock_udp.sendto(reader_status, (UDPHOST, UDPPORT))         
    #recvdata = recv_timeout(sock_udp)
    #status = int.from_bytes(recvdata[(4+int(pk)):(4+int(pk))+1], 'big', signed=False)            
    #reader_status = status & 0x78
    ##################################################
    
    return HttpResponse(json.dumps(online_ctrl), content_type = "application/json")

#endregion


#region Controller Group

def groups_command(group_id):
    controller_grp = ControllerGroups.objects.get(group_id=group_id)
    readers = controller_grp.reader_id.all().values_list('device_zone', flat = True)
    inputs = controller_grp.input_id.all().values_list('device_zone', flat = True)
    outputs = controller_grp.output_id.all().values_list('device_zone', flat = True)

    reader_groups = ['1' if i+1 in readers else x for i,x in enumerate(['0']*128)]
    input_groups = ['1' if i+1 in inputs else x for i,x in enumerate(['0']*448)]
    output_groups = ['1' if i+1 in outputs else x for i,x in enumerate(['0']*352)]
    
    reader_groups = [int(''.join(reader_groups[x:x+8][::-1]), 2) for x in range(0,len(reader_groups),8)]
    input_groups = [int(''.join(input_groups[x:x+8][::-1]), 2) for x in range(0,len(input_groups),8)]
    output_groups = [int(''.join(output_groups[x:x+8][::-1]), 2) for x in range(0,len(output_groups),8)]

    #print(reader_groups)
    #print(input_groups)
    #print(output_groups)

    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        send_byte = [0x80, 0x7B, 0x72, group_id] + reader_groups + input_groups + output_groups
        
        send_byte = calc_checksum(send_byte)
        send_byte = bytearray(send_byte)
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
        sock_udp.close()
    except:
        pass


@permission_required('hardware.add_controllergroups', raise_exception = True)
def new_group(request):
    title = "Add New Group"
    
    index_temp = "event_action/index.html"
    
    special_group_check = False
    #new_group = ControllerGroups.objects.exclude(group_id__range = (51,54)).order_by('-group_id').first()
    #new_group_id = new_group.group_id + 1
    
    new_group_id = 0
    id_list = ControllerGroups.objects.exclude(group_id__range = (51,54)).values_list('group_id', flat = True)
    for i in range(1,51):
        if i not in id_list:
            new_group_id = i
            break
    
    form = GroupsForm(request.POST or None,  initial = {'group_id': new_group_id})
    
    if form.is_valid():
        new_obj = form.save()
        log_change(request, form, None, new_obj)

        groups_command(new_obj.group_id)

        return redirect('hardware:eventact_index')
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
        "special_group_check": special_group_check,
    }
    return render(request, "event_action/group_form.html", context)


@permission_required('hardware.view_controllergroups', raise_exception = True)
def edit_group(request, pk):
    group = get_object_or_404(ControllerGroups, pk = pk)
    title = "Edit %s" %group.name
    
    fire_group = False
    if group.group_id == 53:
        output_i = ControllerGroups.objects.filter(id = pk).values_list("output_id", flat = True)
        output_module1 = ControllerGroups.objects.filter(id = pk, output_id__gte = 13, output_id__lte = 24).values_list("output_id", flat = True)
        output_module2 = ControllerGroups.objects.filter(id = pk, output_id__gte = 25, output_id__lte = 36).values_list("output_id", flat = True)
        output_module3 = ControllerGroups.objects.filter(id = pk, output_id__gte = 37, output_id__lte = 48).values_list("output_id", flat = True)

        form = FireGroupsForm(request.POST or None, instance = group, initial = {'output_module1': output_module1,'output_module2': output_module2, 'output_module3': output_module3})
        fire_group = True
    else:
        form = GroupsForm(request.POST or None, instance = group)
        
    index_temp = "event_action/index.html"
    
    # check if special group, hide reader and input div
    special_group_check = False
    special_group = ControllerGroups.objects.filter(group_id__range = (51, 54))
    for e in special_group:
        if group.group_id == e.group_id :
            special_group_check = True
            break
    
    if form.is_valid():
        old_obj = ControllerGroups.objects.get(pk=group.pk)
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)

        groups_command(new_obj.group_id)
        if special_group_check == True:
            request.session['group_type'] = 1

        return redirect('hardware:eventact_index')
        #return HttpResponse(status = 204)
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
        "special_group_check": special_group_check,
        "fire_group": fire_group,
    }
    return render(request, "event_action/group_form.html", context)

@permission_required('hardware.delete_controllergroups', raise_exception = True)
def delete_group(request, pk):
    group = get_object_or_404(ControllerGroups, pk = pk)
   
    data_wr = bytearray(DEVICEGROUP_INFO_BYTES)
    for i in range(DEVICEGROUP_INFO_BYTES):
        data_wr[i] = 0  
    settings_write(DEVICEGROUP_FILE_NAME, group.group_id - 1, DEVICEGROUP_INFO_BYTES, data_wr) 
    group.delete()
    log_deletion(request, group)
    return redirect('hardware:eventact_index')

#endregion


#region Lift Controller Output

@permission_required('hardware.add_liftcontrolleroutputs', raise_exception = True)
def new_lift(request):
    title = "Add New Lift"
    form = LiftOutputForm(request.POST or None)
    existing_output = list(LiftControllerOutputs.objects.values_list("output_id", flat = True))
    index_temp = "mlg/index.html"
    if form.is_valid():
        new_obj = form.save()
        liftoutput_write()
        log_change(request, form, None, new_obj)
        return redirect('cardholder:mlg_index')
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
        "existing_output": existing_output,
    }
    return render(request, "lift/lift_form.html", context)


@permission_required('hardware.change_liftcontrolleroutputs', raise_exception = True)
def edit_lift(request, pk):
    #lift = get_object_or_404(LiftControllerOutputs, pk = pk)
    title = "Edit Lift"
    readers = LiftControllerOutputs.objects.distinct('reader_no').filter(reader_id = pk)
    reader_no = 0
    for i in readers:
        reader_no = i.reader_no
    existing_reader = LiftControllerOutputs.objects.exclude(reader_id = pk).values('reader_id').distinct()
    #form = LiftOutputForm(request.POST or None, initial = {'reader_id': pk, 'output_list': LiftControllerOutputs.objects.filter(reader_id = pk).values_list("output_id", flat = True)})
    form = EditLiftOutputForm(request.POST or None, initial = {'reader_id': pk, 'output_list': LiftControllerOutputs.objects.filter(reader_id = pk).values_list("output_id", flat = True), 'reader_no': reader_no}, existing_reader = existing_reader)
    index_temp = "mlg/index.html"
    
    existing_output = list(LiftControllerOutputs.objects.exclude(reader_id = pk).values_list("output_id", flat = True))
    
    if form.is_valid():
        #old_obj = DeviceReaders.objects.get(pk = pk)
        new_obj = form.save()
        liftoutput_write()
        mlgsetting_write()
        time.sleep(2)
        #log_change(request, form, old_obj, new_obj)
        return redirect('cardholder:mlg_index')
        #return HttpResponse(status = 204)
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
        "existing_output": existing_output,
    }
    return render(request, "lift/lift_form.html", context)


@permission_required('hardware.delete_liftcontrolleroutputs', raise_exception = True)
def delete_lift(request, pk):
    MlgSettings.objects.filter(reader_id = pk).delete()
    lift = LiftControllerOutputs.objects.filter(reader_id = pk)
    lift.delete()
    liftoutput_write()
    mlgsetting_write()
    time.sleep(2)
    log_deletion(request, DeviceReaders.objects.get(pk = pk))
    return redirect('cardholder:mlg_index')
    

def liftoutput_write():
    data_wr = []
    # get all lift output assignment data
    for k in range(1, 9):
        output_wr = [0 for x in range(22)]
        outputs = LiftControllerOutputs.objects.values_list('output_id', flat = True).filter(reader_no = k).order_by('output_id')
        
        if outputs: # if there is data
            output_list = ['1' if i + 1 in outputs else x for i, x in enumerate(['0'] * 176)]
            output_wr = [int(''.join(output_list[x:x+8][::-1]), 2) for x in range(0,len(output_list),8)]
        data_wr = data_wr + output_wr
            
    
    # get all reader ids
    readers = LiftControllerOutputs.objects.distinct('reader_id', 'reader_no').values('reader_id', 'reader_no')
    reader_list = [0 for x in range(8)]
    for m in range(8):     
        for i in readers:
            if i.get('reader_no') == (m + 1):
                reader_list[m] = i.get('reader_id')
                break        
   
    data_wr = data_wr + reader_list
    data_wr = bytearray(data_wr)
    settings_write(LIFTASSIGNMENT_FILE_NAME, 0, LIFTASSIGNMENT_INFO_BYTES, data_wr)

def mlgsetting_write():
    mlg_list = Mlg.objects.values_list('id', flat = True)
    
    for mlg in mlg_list:
        outputs = ['0']*1408
        lifts = MlgSettings.objects.filter(mlg_id = int(mlg))
        for i in lifts:
            reader_no = LiftControllerOutputs.objects.get(output_id = i.output_id).reader_no
            outputs[(reader_no - 1) * 176 + i.output_id.device_zone - 1] = '1'
        output_groups = [int(''.join(outputs[x:x+8][::-1]), 2) for x in range(0,len(outputs),8)]

        try:
            sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            send_byte = [0x80, 0xB6, 0x56, int(mlg)] + output_groups
            send_byte = calc_checksum(send_byte)
            
            send_byte = bytearray(send_byte)
            sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
            sock_udp.close()
        except:
            pass


#endregion


#region Event Action
def eventact_index(request):
    # read data from bin
    read_group_bin()
    read_action_bin()
    
    try: 
        group_type = request.session['group_type']
    except:
        group_type = 0
        
    
    title = "Event Action"    
    special_group = ControllerGroups.objects.filter(group_id__range = (51, 54)).order_by('group_id')
    groups = ControllerGroups.objects.exclude(group_id__range = (51, 54)).order_by('group_id')
    event_action = EventAction.objects.all().order_by('event_action_id')
    request.session['group_type'] = 0
    context = {
        'title': title,
        'groups': groups,
        'special_group': special_group,
        'event_action': event_action,
        'group_type': int(group_type),
    }
    
    return render(request, "event_action/index.html", context)

def access_bit(data, num):
    base = int(num/8)
    shift = num % 8
    return (data[base] & (1<<shift)) >> shift


# get group from bin file
def read_group_bin():
    group_list = []
    id_list = []
    
    if( os.path.isfile(DEVICEGROUP_FILE_NAME) == False ):
        print("devicegroup_read(): " + DEVICEGROUP_FILE_NAME + " is not exist.")
        return False
#    ControllerGroups.objects.exclude(group_id__range = (51, 54)).delete() # delete all controller groups except 51~54

    ControllerGroups.output_id.through.objects.all().delete() 
    ControllerGroups.input_id.through.objects.all().delete()
    ControllerGroups.reader_id.through.objects.all().delete()

    with open(DEVICEGROUP_FILE_NAME, 'rb') as fd:        
        for i in range(DEVICEGROUP_MAX_SUM): # loop through normal groups
            fd.seek(DEVICEGROUP_INFO_BYTES * i, 0)
            buff = fd.read(DEVICEGROUP_INFO_BYTES)
            group_list.append(buff)
    
    if group_list != '':
        i = 1
        for group in group_list:
            total_data = sum(group[a] for a in range(len(group)))
            if total_data > 0: #create/update the data into database
                
                try:
                    group_obj = ControllerGroups.objects.get(group_id = i)
                except:
                    group_obj = ControllerGroups(group_id = i, name = 'Group ' + str(i), description = 'Group ' + str(i))
                    group_obj.save()
           
                reader = [access_bit(group[0:8],i) for i in range(8 * 8)]            
                input = [access_bit(group[8:36],i) for i in range(28 * 8)]
                output = [access_bit(group[36:58],i) for i in range(22 * 8)]

                for r in range(len(reader)): 
                    if reader[r] == 1: group_obj.reader_id.add(r + 1)
                for n in range(len(input)): 
                    if input[n] == 1: group_obj.input_id.add(n + 1)
                for o in range(len(output)): 
                    if output[o] == 1: group_obj.output_id.add(o + 1)
                id_list.append(i)
                
            i = i + 1           
    else:
        print("length of group_all =", 0)
    
    ControllerGroups.objects.exclude(Q(group_id__in = id_list) | Q(group_id__range = (51, 54))).delete()       

#def read_group_bin():
#    group_list = []
    
#    if( os.path.isfile(DEVICEGROUP_FILE_NAME) == False ):
#        print("devicegroup_read(): " + DEVICEGROUP_FILE_NAME + " is not exist.")
#        return False
    
#    ControllerGroups.objects.exclude(group_id__range = (51, 54)).delete() # delete all controller groups except 51~54
#    ControllerGroups.output_id.through.objects.all().delete() # eventually will delete 51~54 output data
        
#    with open(DEVICEGROUP_FILE_NAME, 'rb') as fd:        
#        for i in range(DEVICEGROUP_MAX_SUM): # loop through normal groups
#            fd.seek(DEVICEGROUP_INFO_BYTES * i, 0)
#            buff = fd.read(DEVICEGROUP_INFO_BYTES)
#            group_list.append(buff)
    
#    if group_list != '':
#        i = 1
#        for group in group_list:
#            total_data = sum(group[a] for a in range(len(group)))
#            if total_data > 0: #create/update the data into database
#                try:
#                    group_obj = ControllerGroups.objects.get(group_id = i)
#                except:
#                    group_obj = ControllerGroups(group_id = i, name = 'Group ' + str(i), description = 'Group ' + str(i))
#                    group_obj.save()
#           
#                reader = [access_bit(group[0:8],i) for i in range(8 * 8)]            
#                input = [access_bit(group[8:36],i) for i in range(28 * 8)]
#                output = [access_bit(group[36:58],i) for i in range(22 * 8)]
               
#                for r in range(len(reader)): 
#                    if reader[r] == 1: group_obj.reader_id.add(r + 1)
#                for n in range(len(input)): 
#                    if input[n] == 1: group_obj.input_id.add(n + 1)
#                for o in range(len(output)): 
#                    if output[o] == 1: group_obj.output_id.add(o + 1)
                
#            i = i + 1           
#    else:
#        print("length of group_all =", 0)       
  
    
# get action from bin file
def read_action_bin():
    action_list = []
    id_list = []
    if( os.path.isfile(ACTION_FILE_NAME) == False ):
        print("devicegroup_read(): " + file_name + " is not exist.")
        return False
        
    with open(ACTION_FILE_NAME, 'rb') as fd:        
        for i in range(ACTION_MAX_SUM): # loop through normal action
            fd.seek(ACTION_INFO_BYTES * i, 0)
            buff = fd.read(ACTION_INFO_BYTES)
            action_list.append(buff)
    
    if action_list != '':
        i = 1
        for action in action_list:
            #check if data exists:
            total_data = sum(action[a] for a in range(len(action)))
            
            if total_data > 0: #create/update the data into database 
                try:
                    event_id = EventAction.objects.get(event_action_id = i).id
                except:
                    event_id = 0
                    
                host_event = True if int(action[0]) == 1 else False 
                terminal_event = True if int(action[1]) == 1 else False
                rdr_cmd = int(action[3]) 
                in_cmd = int(action[4])
                out_cmd = int(action[5])
                name = 'Action ' + str(i)

                try: 
                    group_id = ControllerGroups.objects.get(group_id = int(action[2])).id  
                    id_list.append(i)
                    if event_id > 0:
                        obj = EventAction.objects.filter(event_action_id = i).update(reader_command = rdr_cmd, input_command = in_cmd, output_command = out_cmd, group_id = group_id, send_host_event = host_event, send_terminal_event = terminal_event)
                    else:
                        obj = EventAction.objects.create(event_action_id = i, name = name, reader_command = rdr_cmd, input_command = in_cmd, output_command = out_cmd, group_id_id = group_id, send_host_event = host_event, send_terminal_event = terminal_event)              
                except:
                    pass
            i = i + 1           
    else:
        print("length of group_all =", 0)
    EventAction.objects.exclude(event_action_id__in = id_list).delete() # delete all eventaction except in bin file             
    return action_list 
 
#def read_action_bin():
#    action_list = []
    
#    if( os.path.isfile(ACTION_FILE_NAME) == False ):
#        print("devicegroup_read(): " + file_name + " is not exist.")
#        return False
    
#    EventAction.objects.all().delete() #clear all data    
    
#    with open(ACTION_FILE_NAME, 'rb') as fd:        
#        for i in range(ACTION_MAX_SUM): # loop through normal action
#            fd.seek(ACTION_INFO_BYTES * i, 0)
#            buff = fd.read(ACTION_INFO_BYTES)
#            action_list.append(buff)
    
#    if action_list != '':
#        i = 1
#        for action in action_list:
#            #check if data exists:
#            total_data = sum(action[a] for a in range(len(action)))
            #print(total_data)
#            if total_data > 0: #create/update the data into database 
                    
#                host_event = True if int(action[0]) == 1 else False 
#                terminal_event = True if int(action[1]) == 1 else False
#                rdr_cmd = int(action[3]) 
#                in_cmd = int(action[4])
#                out_cmd = int(action[5])
#                name = 'Action ' + str(i)
                
#                try:
#                    group_id = ControllerGroups.objects.get(group_id = int(action[2])).id  
#                    obj = EventAction.objects.create(event_action_id = i, name = name, reader_command = rdr_cmd, input_command = in_cmd, output_command = out_cmd, group_id_id = group_id, send_host_event = host_event, send_terminal_event = terminal_event)
#                except:                   
#                    pass
   
#            i = i + 1           
#    else:
#        print("length of group_all =", 0)  
             
#    return action_list 
    
def eventact_command(eventact_obj):
    rd_cmd = eventact_obj.reader_command if eventact_obj.reader_command else 0
    in_cmd = eventact_obj.input_command if eventact_obj.input_command else 0
    out_cmd = eventact_obj.output_command if eventact_obj.output_command else 0

    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        #send_byte = [0x80, 0x0C, 0x73, eventact_obj.id, int(eventact_obj.send_host_event), int(eventact_obj.send_terminal_event), eventact_obj.group_id.group_id, rd_cmd, in_cmd, out_cmd]
        send_byte = [0x80, 0x0C, 0x73, eventact_obj.event_action_id, int(eventact_obj.send_host_event), int(eventact_obj.send_terminal_event), eventact_obj.group_id.group_id, rd_cmd, in_cmd, out_cmd]
        
        send_byte = calc_checksum(send_byte)
        send_byte = bytearray(send_byte)
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
        sock_udp.close()
        
    except:
        pass

@permission_required('hardware.add_eventaction', raise_exception = True)
def new_eventact(request):
    title = "Add New Event Action"
    
    new_eventact_id = 0
    id_list = EventAction.objects.values_list('event_action_id', flat = True)
    for i in range(1,55):
        if i not in id_list:
            new_eventact_id = i
            break 
    
    form = EventActionForm(request.POST or None, initial={'event_action_id': new_eventact_id, 'send_host_event': True, 'send_terminal_event': True})
    index_temp = "event_action/index.html"
    if form.is_valid():
        new_obj = form.save()
        log_change(request, form, None, new_obj)

        eventact_command(new_obj)

        return redirect('hardware:eventact_index')
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "form.html", context)


@permission_required('hardware.change_eventaction', raise_exception = True)
def edit_eventact(request, pk):
    eventact = get_object_or_404(EventAction, pk = pk)
    title = "Edit %s" %eventact.name
    form = EventActionForm(request.POST or None, instance = eventact)
    index_temp = "event_action/index.html"
    if form.is_valid():
        old_obj = EventAction.objects.get(pk=eventact.pk)
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)

        eventact_command(new_obj)

        return redirect('hardware:eventact_index')
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "form.html", context)


@permission_required('hardware.delete_eventaction', raise_exception = True)
def del_eventact(request, pk):
    eventact = get_object_or_404(EventAction, pk = pk)
    
    data_wr = bytearray(ACTION_INFO_BYTES)
    for i in range(ACTION_INFO_BYTES):
        data_wr[i] = 0
    
    settings_write(ACTION_FILE_NAME, eventact.event_action_id - 1, ACTION_INFO_BYTES, data_wr) 
    
    eventact.delete()
    log_deletion(request, eventact)
    return redirect('hardware:eventact_index')
    
def update_eventact(request):
    data = request.POST
    devicetype = request.POST['devicetype']
    try:
        device_zone_high_byte, device_zone_low_byte = split_device_zone(int(data['deviceno']))
    except Exception as e:
        print('Failed to split device zone: ' + str(e))
        return JsonResponse('Failed to save!', safe=False)
    if devicetype == 'input':
        device = DeviceInputs.objects.get(id = data.get('deviceno'))
        try:
            device_action = DeviceInputsAction.objects.get(input_id_id = data.get('deviceno'))
        except Exception as e:
            device_action = DeviceInputsAction.objects.create(input_id_id = data.get('deviceno'))
    elif devicetype == 'reader':
        device = DeviceReaders.objects.get(id = data.get('deviceno'))
        try:
            device_action = DeviceReadersAction.objects.get(reader_id_id = data.get('deviceno'))
        except Exception as e:
            device_action = DeviceReadersAction.objects.create(reader_id_id = data.get('deviceno'))
    else:
        print('device type not found')
        return JsonResponse('Failed to save!', safe=False)
    try:
        eventact = {k:data[k] for k in data if k not in ['devicetype', 'deviceno', 'csrfmiddlewaretoken']}
        reader_action_field = ['grant_action', 'deny_action', 'guard_tour_action', 'engineer_action', 'vip_action', 'management_action', 'dotl_action', 'door_force_action', 'dotl_restore_action', 'force_open_restore_action','grant_script', 'deny_script', 'guard_tour_script', 'engineer_script', 'vip_script', 'management_script', 'dotl_script', 'door_force_script', 'dotl_restore_script', 'force_open_restore_script',
        'grant_prescript', 'deny_prescript', 'guard_tour_prescript', 'engineer_prescript', 'vip_prescript', 'management_prescript', 'dotl_prescript', 'door_force_prescript', 'dotl_restore_prescript', 'force_open_restore_prescript']
        input_action_field = ['alarm_action', 'restore_action', 'fault_action', 'alarm_script', 'restore_script', 'fault_script', 'alarm_prescript', 'restore_prescript', 'fault_prescript']
        for k, v in eventact.items():
            if v:
                if k in reader_action_field and devicetype == 'reader':
                    setattr(device_action, k, v)
                elif k in input_action_field and devicetype == 'input':
                    setattr(device_action, k, v)
                else:
                    setattr(device, k, v)
            else:
                setattr(device, k, None)
                setattr(device_action, k, 0)
        
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        if devicetype == 'reader':
            update_list =  request.POST.getlist('updatelist')
            grant_eventact = int(data['grant_eventact']) if data['grant_eventact'] else 0
            deny_eventact = int(data['deny_eventact']) if data['deny_eventact'] else 0
            guard_tour_eventact = int(data['guard_tour_eventact']) if data['guard_tour_eventact'] else 0
            engineer_eventact = int(data['engineer_eventact']) if data['engineer_eventact'] else 0
            vip_eventact = int(data['vip_eventact']) if data['vip_eventact'] else 0
            management_eventact = int(data['management_eventact']) if data['management_eventact'] else 0
            dotl_eventact = int(data['dotl_eventact']) if data['dotl_eventact'] else 0
            door_force_eventact = int(data['door_force_eventact']) if data['door_force_eventact'] else 0
            dotl_restore_eventact = int(data['dotl_restore_eventact']) if data['dotl_restore_eventact'] else 0
            force_open_restore_eventact = int(data['force_open_restore_eventact']) if data['force_open_restore_eventact'] else 0 
           
            #update_data = ast.literal_eval(update_list[0])
            update_data = update_list[0].split(",")
            
            for i in range(0,len(update_data)):
                update_data[i]=int(update_data[i]) 
            apbresettime_msb, apbresettime_lsb = split_device_zone(update_data[18])
            
            send_byte = [0x80, 0x1D, 0x78, 0x55, 0x52, device_zone_high_byte, device_zone_low_byte, update_data[0], update_data[1], update_data[2],
            update_data[3], update_data[4], update_data[5], update_data[6], update_data[7], update_data[8],
            update_data[9], update_data[10], update_data[11], update_data[12], update_data[13], update_data[14],
            update_data[15], update_data[16], update_data[17], apbresettime_msb, apbresettime_lsb,
            grant_eventact, deny_eventact, guard_tour_eventact, engineer_eventact, vip_eventact, management_eventact,
            dotl_eventact, door_force_eventact, dotl_restore_eventact, force_open_restore_eventact]
            
            
        elif devicetype == 'input':
            send_byte = [0x80, 0x11, 0x78, 0x55, 0x49, device_zone_high_byte, device_zone_low_byte,
            int(data.get('NormalIsolate')) if data.get('NormalIsolate') else 0,
            int(data.get('Armmode')) if data.get('Armmode') else 0,
            int(data.get('DisarmSchID')) if 'DisarmSchID' in locals() else 0,
            int(data.get('ArmDisarmDelay')) if data.get('ArmDisarmDelay') else 0,
            int(data.get('LineSupervision')) if data.get('LineSupervision') else 0,
            int(data.get('alarm_eventact')) if data.get('alarm_eventact') else 0,
            int(data.get('restore_eventact')) if data.get('restore_eventact') else 0,
            int(data.get('fault_eventact')) if data.get('fault_eventact') else 0]
        
        send_byte = calc_checksum(send_byte)
        send_byte = bytearray(send_byte)
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
        sock_udp.close()
        
        device_action.save()
        device.save()
        return HttpResponse(status = 204)
    except Exception as e:
        print('Failed: '+ str(e))
        pass

    return HttpResponse(status = 200)
    
def floorplan_eventact(request, pk):
    print('FLOORPLAN EVENTACT')
    eventact = get_object_or_404(EventAction, pk = pk)
    group = ControllerGroups.objects.get(id = eventact.group_id_id)
    
    readers = group.reader_id.all().values_list('device_zone', flat = True)
    inputs = group.input_id.all().values_list('device_zone', flat = True)
    outputs = group.output_id.all().values_list('device_zone', flat = True)
    
    reader_cmd = str(eventact.reader_command)
    input_cmd = str(eventact.input_command)
    output_cmd = str(eventact.output_command)
    
    reader_dict = {'1': 0x33, '2': 0x31, '3': 0x32, '4': 0x34, '7': 0x35}
    for r in readers:
        device_zone_high_byte, device_zone_low_byte = split_device_zone(r)
        if reader_cmd in list(reader_dict.keys()):
            send_byte = [0x80, 0x0A, 0x78, 0x41, 0x52, device_zone_high_byte, device_zone_low_byte, reader_dict[reader_cmd]]
            controller_log(request, DeviceReaders.objects.get(device_zone = int(r)))
        elif reader_cmd == '5' or reader_cmd == '6':
            iso_norm = {'5': 2, '6': 1}
            send_byte = [0x80, 0x09, 0x6D, device_zone_high_byte, device_zone_low_byte, iso_norm[reader_cmd], 1]
        else:
            break
        
        if reader_cmd != 0:            
            try:
                sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
                sock_udp.close()
            except:
                pass
    
    for i in inputs:
        device_zone_high_byte, device_zone_low_byte = split_device_zone(i)
        if input_cmd == '1' or input_cmd == '2':
            send_byte = [0x80, 0x0A, 0x78, 0x41, 0x49, device_zone_high_byte, device_zone_low_byte, int(input_cmd)]
            controller_log(request, DeviceInputs.objects.get(pk = int(i)))
        elif input_cmd == '3' or input_cmd == 4:
            iso_norm = {'3': 2, '4': 1}
            send_byte = [0x80, 0x09, 0x6D, device_zone_high_byte, device_zone_low_byte, iso_norm[input_cmd], 2]
        else:
            break
        
        if input_cmd != 0:
            try:
                sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
                sock_udp.close()
            except:
                pass
    
    for o in outputs:
        device_zone_high_byte, device_zone_low_byte = split_device_zone(o)
        if output_cmd == '1' or output_cmd == '2':
            print('OUTPUT CMD')
            if output_cmd == '2':
                output_cmd = '0'
            send_byte = [0x80, 0x0A, 0x78, 0x41, 0x4F, device_zone_high_byte, device_zone_low_byte, int(output_cmd)]
            controller_log(request, DeviceOutputs.objects.get(pk = int(o)))
        elif output_cmd == '3' or output_cmd == 4:
            iso_norm = {'3': 2, '4': 1}
            send_byte = [0x80, 0x09, 0x6D, device_zone_high_byte, device_zone_low_byte, iso_norm[output_cmd], 3]
        
        if output_cmd != 0:
            try:
                sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
                sock_udp.close()
            except:
                pass 
    return HttpResponse(status = 204)    
#endregion


#region Datetime

def datetime_index(request):
    now = strftime("%a,%d %b %Y %H:%M:%S", gmtime())
    #now = strftime("%a,%d %b %Y %H:%M:%S", localtime())
    context = {
         'time': now,
    }
    #test
    
    #ntp server
    #try:
    #    import ntplib
    #    client = ntplib.NTPClient()
    #    response = client.request('pool.ntp.org', version=1)
    #    os.system('date ' + time.strftime('%m%d%H%M%Y.%S',time.localtime(response.tx_time)))
    #    print(ctime(response.tx_time))
    #    print(time.strftime('%m%d%H%M%Y.%S',time.localtime(response.tx_time)))
    #except Exception as error:
    #    print('NTP error')
    #    print(error)
    #    pass
    
    # 2nd try
    #import struct
    #import sys
    #addr = '0.de.pool.ntp.org'
    #addr = '0.asia.pool.ntp.org'
    #REF_TIME_1970 = 2208988800      # Reference time
    #client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    #data = '\x1b' + 47 * '\0'
    #client.sendto(data.encode(), (addr, 123))
    #data, address = client.recvfrom( 1024 )
    #if data:
    #    t = struct.unpack( '!12I', data )[10]
    #    t -= REF_TIME_1970
    #    #print(time.ctime(t),t)
    #    print(time.ctime(t).replace("  "," "))
    
    return render(request, 'datetime/index.html', context)
   

def datetime_json(request):
#     if request.POST.has_key('client_response'): 
    date_time = request.POST.getlist('datetime_value[]') 
    
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    date_time = list(map(int, date_time))
    if date_time[0] < 2000:
        return HttpResponse(status = 204)
    send_byte = [0x80, 0x0D, 0x78, 0x54, 0x55, date_time[0]-2000, date_time[1], date_time[2],
                date_time[3], date_time[4], date_time[5]]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    try :          
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
    except:
        pass
    sock_udp.close()

    return HttpResponse(status = 204)

def datetime_json2(request):
    date_time = request.POST.getlist('datetime_value[]') 
    
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    date_time = list(map(int, date_time))
    if date_time[0] < 2000:
        return HttpResponse(status = 204)
    #send_byte = [0x80, 0x0C, 0x43, date_time[0]-2000, date_time[1], date_time[2],
    #            date_time[3], date_time[4], date_time[5], date_time[6]]
    send_byte = [0x80, 0x0C, 0x43, 0x12, 0xA, 0x1A, 0x4, 0xA, 0x3B, 0x3B]
    #print(send_byte)
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    for x in send_byte:
        print(hex(x), end = ',')
    print('')
    #print(send_byte)F
    try :          
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
    except:
        pass
    sock_udp.close()

    return HttpResponse(status = 204)


def dateTime_update(request):
#    now = datetime.now()
    now = strftime("%a,%d %b %Y %H:%M:%S", gmtime())
#   now = strftime("%a,%d %b %Y %H:%M:%S", localtime())
    time_dict = {"Time":now}
    return HttpResponse(json.dumps(time_dict), content_type='application/json')

#endregion


#region Communication

def getmac(interface):
    mac_file = '/etc/network/mac_addresses.conf'
    default_mac = "00:00:00:00:00:00"

    try:
        with open(mac_file, 'r') as f:
            for line in f:
                if line.strip() and not line.startswith('#'):
                    iface, mac = line.strip().split()
                    if iface == interface:
                        return mac
    except FileNotFoundError:
        print(f"Warning: {mac_file} not found.")
    except Exception as e:
        print(f"Error reading {mac_file}: {e}")

    return default_mac


@csrf_exempt
def communication_index(request):
    if request.method == "POST":
        data = json.loads(request.body)
        filename = FILE_SYSTEM_CONFIG

        # Direct-to-Cloud
        update_system_config_file(
            filename,
            "NETWORK",
            "TcpMode",
            "CLIENT" if data.get("direct_to_cloud") else "SERVER",
        )
        update_system_config_file(
            filename, "NETWORK", "TcpServerIp", str(data.get("ibss_ip_address"))
        )
        update_system_config_file(
            filename, "NETWORK", "TcpServerPort", str(data.get("ibss_port"))
        )

        # Network
        update_system_config_file(
            filename,
            "NETWORK",
            "DualNetBridge",
            "ENABLE" if data.get("dual_network_port") else "DISABLE",
        )

        update_system_config_file(
            filename,
            "NETWORK",
            "ControllerNameLAN1",
            str(data.get("controller_name_lan1")),
        )
        update_system_config_file(
            filename, "NETWORK", "IpAddressLAN1", f'"{data.get("ip_address_lan1")}"'
        )
        update_system_config_file(
            filename, "NETWORK", "GatewayLAN1", f'"{data.get("gateway_lan1")}"'
        )
        update_system_config_file(
            filename, "NETWORK", "SubnetMaskLAN1", f'"{data.get("subnet_mask_lan1")}"'
        )
        update_system_config_file(
            filename, "NETWORK", "MacAddressLAN1", f'"{data.get("mac_address_lan1")}"'
        )

        update_system_config_file(
            filename,
            "NETWORK",
            "ControllerNameLAN2",
            str(data.get("controller_name_lan2")),
        )
        update_system_config_file(
            filename, "NETWORK", "IpAddressLAN2", f'"{data.get("ip_address_lan2")}"'
        )
        update_system_config_file(
            filename, "NETWORK", "GatewayLAN2", f'"{data.get("gateway_lan2")}"'
        )
        update_system_config_file(
            filename, "NETWORK", "SubnetMaskLAN2", f'"{data.get("subnet_mask_lan2")}"'
        )
        update_system_config_file(
            filename, "NETWORK", "MacAddressLAN2", f'"{data.get("mac_address_lan2")}"'
        )

        # RS485(DEV) Protocols
        update_system_config_file(
            filename, "READER", "Protocol", str(data.get("protocol"))
        )
        update_system_config_file(
            filename, "READER", "BaudRate", str(data.get("baud_rate"))
        )

        # CAN Bus
        update_system_config_file(
            filename,
            "CANBUS",
            "CanBus0",
            "ENABLE" if data.get("canbus1") else "DISABLE",
        )
        update_system_config_file(
            filename,
            "CANBUS",
            "CanBus1",
            "ENABLE" if data.get("canbus2") else "DISABLE",
        )

        # Data Encryption
        update_system_config_file(
            filename,
            "READER",
            "Sam",
            "ENABLE" if data.get("on_board_sam") else "DISABLE",
        )
        update_system_config_file(
            filename, "NETWORK", "TcpHashType", str(data.get("type_of_hashing"))
        )

        subprocess.call("/etc/init.d/S40network restart", shell=True)

        return JsonResponse({"status": "success"})
    else:
        config = CaseSensitiveConfigParser()
        config.read(FILE_SYSTEM_CONFIG)
        tcp_mode_dict = {"CLIENT": 1, "SERVER": 0}
        direct_to_cloud = tcp_mode_dict[config.get("NETWORK", "TcpMode")]
        ibss_ip_address = config.get("NETWORK", "TcpServerIp")
        ibss_port = config.get("NETWORK", "TcpServerPort")
        direct_to_cloud_data = {
            "direct_to_cloud": direct_to_cloud,
            "ibss_ip_address": ibss_ip_address,
            "ibss_port": ibss_port,
        }

        dual_network_port_dict = {"ENABLE": 1, "DISABLE": 0}
        dual_network_port = dual_network_port_dict[
            config.get("NETWORK", "DualNetBridge")
        ]
        controller_name_lan1 = "Asis"
        ip_address_lan1 = ""
        gateway_lan1 = ""
        subnet_mask_lan1 = ""
        mac_address_lan1 = ""
        controller_name_lan2 = "Asis"
        ip_address_lan2 = ""
        gateway_lan2 = ""
        subnet_mask_lan2 = ""
        mac_address_lan2 = ""
        with open("/etc/network/interfaces") as network_file:
            for line in network_file:
                if line.strip():
                    words = line.split()
                    try:
                        if words[0] == "address":
                            ip_address_lan2 = words[1]
                            ip_address_lan1 = words[1]
                        elif words[0] == "gateway":
                            gateway_lan2 = words[1]
                            gateway_lan1 = words[1]
                        elif words[0] == "netmask":
                            subnet_mask_lan2 = words[1]
                            subnet_mask_lan1 = words[1]
                    except ValueError:
                        pass
        mac_address_lan1 = getmac("eth0")
        mac_address_lan2 = getmac("eth1")
        eth0data = {
            "controller_name_lan1": controller_name_lan1,
            "ip_address_lan1": ip_address_lan1,
            "gateway_lan1": gateway_lan1,
            "subnet_mask_lan1": subnet_mask_lan1,
            "mac_address_lan1": mac_address_lan1,
        }
        eth1data = {
            "controller_name_lan2": controller_name_lan2,
            "ip_address_lan2": ip_address_lan2,
            "gateway_lan2": gateway_lan2,
            "subnet_mask_lan2": subnet_mask_lan2,
            "mac_address_lan2": mac_address_lan2,
        }

        protocol = config.get("READER", "Protocol")
        baud_rate = config.get("READER", "BaudRate")

        canbus0_dict = {"ENABLE": 1, "DISABLE": 0}
        canbus0 = canbus0_dict[config.get("CANBUS", "CanBus0")]
        canbus1_dict = {"ENABLE": 1, "DISABLE": 0}
        canbus1 = canbus1_dict[config.get("CANBUS", "CanBus1")]

        sam_dict = {"ENABLE": 1, "DISABLE": 0}
        sam = sam_dict[config.get("READER", "Sam")]

        tcp_hash_type_dict = {
            "NONE": 0,
            "MD5": 1,
            "SHA1": 2,
            "SHA224": 3,
            "SHA256": 4,
            "SHA384": 5,
            "SHA512": 6,
        }
        type_of_hashing = tcp_hash_type_dict[config.get("NETWORK", "TcpHashType")]

        ethhost = socket.gethostname()
        logname = "root"

        context = {
            "direct_to_cloud_data": direct_to_cloud_data,
            "dual_network_port": dual_network_port,
            "eth0data": eth0data,
            "eth1data": eth1data,
            "protocol": protocol,
            "baud_rate": baud_rate,
            "canbus0": canbus0,
            "canbus1": canbus1,
            "sam": sam,
            "type_of_hashing": type_of_hashing,
            "ethhost": ethhost,
            "logname": logname,
        }
        return render(request, "communication/index.html", context)

def readReaderType():
    protocol = 0
    #with open('/root/readerType.ini') as infile:
    #    for line in infile:
    #        if line.strip():
    #            words = line.split()
    #            try:
    #                if words[0] == 'ASIS':
    #                    protocol = 1
    #                elif words[0] == 'CLEX':
    #                    protocol = 2
    #                elif words[0] == 'OSDP':
    #                    protocol = 3
                          
    #           except ValueError:
    #                pass
    try:
        config = ConfigParser()
        config.read(FILE_SYSTEM_CONFIG)
        protocol_dict = {'ADNET': 1, 'CLEX': 2, 'OSDP': 3}
        reader_setting = config.get('READER', 'Protocol')
        protocol = protocol_dict[reader_setting]
    except:
        pass
    
    return protocol
    
def readControllerType():
    try:
        DeviceReaders.objects.all().update(is_active = False)
        DeviceInputs.objects.all().update(is_active = False)
        DeviceOutputs.objects.all().update(is_active = False)
    except:
        print('Update is_active error')
    
    device = {}
    #1. get total registered module:
    try:
        modules = ModuleConfig.objects.filter(address__range = (129, 143)).exclude(model_no = '').order_by('id')    # IO modules
    except:
        print('Update is_active error')
    
    # P908 & P918, P904 & P914 always have the same range
    range = {'reader': 16, 'input': 24, 'output': 12}
    
    #2. get controller type
    #with open('/root/controllerType.ini') as infile:
        #for line in infile:
        #    if line.strip():
        #        words = line.split()
        #        try:
        #            if words[0] == 'P904':
        #                range = {'reader': 8, 'input': 16, 'output': 4}
        #        except ValueError as e:
        #            print(e)
        #            pass
    try:
        with open(MASTERBOARDTYPE_FILE_NAME, 'r') as infile:
            master_type = infile.read(4)
            if master_type == 'P904':
                range = {'reader': 8, 'input': 16, 'output': 4}
    except Exception as e:
        print(e)
        pass
    
    try:
        readers = DeviceReaders.objects.filter(device_zone__range = (1, 1 + range['reader'] - 1)).update(is_active = True) #1,16
        inputs = DeviceInputs.objects.filter(device_zone__range = (1, 1 + range['input'] - 1)).update(is_active = True) #1,24
        outputs = DeviceOutputs.objects.filter(device_zone__range = (1, 1 + range['output'] - 1)).update(is_active = True) #1,12
                    
        #3. get total device
    
        for i in modules:
            if 129 <= i.address <= 135:
                if i.model_no == 'P918':
                    device_range = {'reader': 16, 'input': 24, 'output': 12}
                else:
                    device_range = {'reader': 8, 'input': 16, 'output': 4}        
                     
                if i.address == 129:
                    slave_reader = DeviceReaders.objects.filter(device_zone__range = (17, 17 + device_range['reader'] - 1)).update(is_active = True) #17,32
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (25, 25 + device_range['input'] - 1)).update(is_active = True) #25,48
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (13, 13 + device_range['output'] - 1)).update(is_active = True) #13,24    
                elif i.address == 130:
                    slave_reader = DeviceReaders.objects.filter(device_zone__range = (33, 33 + device_range['reader'] - 1)).update(is_active = True) #33,48
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (49, 49 + device_range['input'] - 1)).update(is_active = True) #49,72
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (25, 25 + device_range['output'] - 1)).update(is_active = True) #25,36
                elif i.address == 131:
                    slave_reader = DeviceReaders.objects.filter(device_zone__range = (49, 49 + device_range['reader'] - 1)).update(is_active = True) #49,64
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (73, 73 + device_range['input'] - 1)).update(is_active = True) #73,96
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (37, 37 + device_range['output'] - 1)).update(is_active = True) #37,48
                elif i.address == 132:
                    slave_reader = DeviceReaders.objects.filter(device_zone__range = (65, 65 + device_range['reader'] - 1)).update(is_active = True)
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (97, 97 + device_range['input'] - 1)).update(is_active = True)
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (49, 49 + device_range['output'] - 1)).update(is_active = True)
                elif i.address == 133:
                    slave_reader = DeviceReaders.objects.filter(device_zone__range = (81, 81 + device_range['reader'] - 1)).update(is_active = True)
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (121, 121 + device_range['input'] - 1)).update(is_active = True)
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (61, 61 + device_range['output'] - 1)).update(is_active = True)
                elif i.address == 134:
                    slave_reader = DeviceReaders.objects.filter(device_zone__range = (97, 97 + device_range['reader'] - 1)).update(is_active = True)
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (145, 145 + device_range['input'] - 1)).update(is_active = True)
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (73, 73 + device_range['output'] - 1)).update(is_active = True)
                elif i.address == 135:
                    slave_reader = DeviceReaders.objects.filter(device_zone__range = (113, 113 + device_range['reader'] - 1)).update(is_active = True)
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (169, 169 + device_range['input'] - 1)).update(is_active = True)
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (85, 85 + device_range['output'] - 1)).update(is_active = True)
            elif 136 <= i.address <= 143:
                if i.model_no == 'P920':
                    io_range = {'reader': 0, 'input': 32, 'output': 8}
                else:
                    io_range = {'reader': 0, 'input': 8, 'output': 32}           
            
                if i.address == 136:
                    slave_reader = []
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (193, 193 + io_range['input'] - 1)).update(is_active = True) #193,224
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (97, 97 + io_range['output'] - 1)).update(is_active = True) #97,128
                elif i.address == 137:
                    slave_reader = []
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (225, 225 + io_range['input'] - 1)).update(is_active = True)
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (129, 129 + io_range['output'] - 1)).update(is_active = True)
                elif i.address == 138:
                    slave_reader = []
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (257, 257 + io_range['input'] - 1)).update(is_active = True)
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (161, 161 + io_range['output'] - 1)).update(is_active = True)
                elif i.address == 139:
                    slave_reader = []
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (289, 289 + io_range['input'] - 1)).update(is_active = True)
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (193, 193 + io_range['output'] - 1)).update(is_active = True)
                elif i.address == 140:
                    slave_reader = []
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (321, 321 + io_range['input'] - 1)).update(is_active = True)
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (225, 225 + io_range['output'] - 1)).update(is_active = True)
                elif i.address == 141:
                    slave_reader = []
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (353, 353 + io_range['input'] - 1)).update(is_active = True)
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (257, 257 + io_range['output'] - 1)).update(is_active = True)
                elif i.address == 142:
                    slave_reader = []
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (385, 385 + io_range['input'] - 1)).update(is_active = True)
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (289, 289 + io_range['output'] - 1)).update(is_active = True)
                elif i.address == 143:
                    slave_reader = []
                    slave_input = DeviceInputs.objects.filter(device_zone__range = (417, 417 + io_range['input'] - 1)).update(is_active = True)
                    slave_output = DeviceOutputs.objects.filter(device_zone__range = (321, 321 + io_range['output'] - 1)).update(is_active = True)
                        
            #readers.append(slave_reader)
            #inputs.append(slave_input)
            #outputs.append(slave_output)
    except:
        print('error update is_active')
    #4. to update column active (true/false) in each device, b4 that need to create active column in each device table with default value is TRUE
    #readers.update(is_active = True)
    #inputs.update(is_active = True)
    #outputs.update(is_active = True)    
    
    #device = {'readers': readers, 'inputs': inputs, 'outputs': outputs}
    #return device

def readScriptSetting(request):
    status = 0
    try:
        config = ConfigParser()
        config.read(FILE_SYSTEM_CONFIG)
        status_dict = {'ENABLE': 1, 'DISABLE': 0}
        script_setting = config.get('SCRIPT', 'PythonScript')
        status = status_dict[script_setting]
    except:
        #pass
        status = 0
    
    return status
    

def scriptSetting(request):
    status = 0
    try:
        config = ConfigParser()
        config.read(FILE_SYSTEM_CONFIG)
        status_dict = {'ENABLE': 1, 'DISABLE': 0}
        script_setting = config.get('SCRIPT', 'PythonScript')
        status = status_dict[script_setting]
    except:
        status = 0
    return JsonResponse(status, safe=False)

def eth0setting(request):

    eth0_value = request.POST.getlist('eth0value[]') 
    
    lines = [] 
    modify_flag = 0
    with open('/etc/network/interfaces') as infile:
        device = 0
        for line in infile:
            if line.strip():
                words = line.split()
                try:
                    if words[0] == 'address': 
                        if words[1] != eth0_value[1]:    
                            line = line.replace(words[1], eth0_value[1])
                            modify_flag = 1
                    elif words[0] == 'netmask': 
                        if words[1] != eth0_value[2]:
                            line = line.replace(words[1], eth0_value[2])
                            modify_flag = 1
                    elif words[0] == 'gateway': 
                        if words[1] != eth0_value[3]:
                            line = line.replace(words[1], eth0_value[3])
                            modify_flag = 1
                     
                except ValueError:
                    pass   
            lines.append(line)
    with open('/etc/network/interfaces', 'w') as outfile:
        for line in lines:
            outfile.write(line)
    
    ethhost = socket.gethostname()
    if  ethhost != eth0_value[0]:
        system(eth0_value[0]) 
    
    if modify_flag:
#         system(sync)
        subprocess.call("/etc/init.d/S40network restart", shell = True)
        system('sync')
        print("IP addr changed: system will reboot in 5 sec...")
        time.sleep(5)
        print("system rebooting...")
        system('reboot')

    return HttpResponse(status = 204)


def eth1setting(request):

    eth1_value = request.POST.getlist('eth0value[]') 
    
    lines = [] 
    modify_flag = 0
    with open('/etc/network/interfaces') as infile:
        device = 0
        for line in infile:
            if line.strip():
                words = line.split()
                try: 
                    if words[0] == 'address': 
                        if words[1] != eth1_value[1]:    
                            line = line.replace(words[1], eth1_value[1])
                            modify_flag = 1
                    elif words[0] == 'netmask': 
                        if words[1] != eth1_value[2]:
                            line = line.replace(words[1], eth1_value[2])
                            modify_flag = 1
                    elif words[0] == 'gateway': 
                        if words[1] != eth1_value[3]:
                            line = line.replace(words[1], eth1_value[3])
                            modify_flag = 1
                     
                except ValueError:
                    pass   
            lines.append(line)
    with open('/etc/network/interfaces', 'w') as outfile:
        for line in lines:
            outfile.write(line)
    
    ethhost = socket.gethostname()
    if  ethhost != eth1_value[0]:
        system(eth1_value[0]) 
    
    if modify_flag:
#         system(sync)
        subprocess.call("/etc/init.d/S40network restart", shell = True)
        system('sync')
        print("IP addr changed: system will reboot in 5 sec...")
        time.sleep(5)
        print("system rebooting...")
        system('reboot')

    return HttpResponse(status = 204)

def set_protocol(request):
    protocol_dict = {'ADNET': 1, 'CLEX': 2, 'OSDP': 3}
    new_protocol = protocol_dict.get(request.POST.get('protocol'))
    reboot_flag = int(request.POST.get('reboot'))
    #protocol_list = ['ASIS', 'CLEX', 'OSDP']
    
    #lines = [] 
    modify_flag = 0
    #with open('/root/readerType.ini') as infile:
    #    old_protocol = 0
    #    for line in infile:
    #        if line.strip():
    #            words = line.split()
    #            try:
    #                if words[0] == 'ASIS':
    #                    old_protocol = 1
    #                elif words[0] == 'CLEX':
    #                    old_protocol = 2
    #                elif words[0] == 'OSDP':
    #                    old_protocol = 3
    #                
    #                if new_protocol != old_protocol:
    #                    modify_flag = 1
    #                    line = line.replace(words[0], protocol_list[new_protocol - 1])
                     
    #            except ValueError:
    #                pass   
    #        lines.append(line)
    
    #if modify_flag == 1:
    #    with open('/root/readerType.ini', 'w') as outfile:
    #        for line in lines:
    #            outfile.write(line)
    try:
        config = ConfigParser()
        config.read(FILE_SYSTEM_CONFIG)
        old_protocol = 0
    
        reader_setting = config.get('READER', 'Protocol')
        old_protocol = protocol_dict[reader_setting]
        if new_protocol != old_protocol:
            config.set('READER', 'Protocol', list(protocol_dict.keys())[list(protocol_dict.values()).index(new_protocol)])
            with open(FILE_SYSTEM_CONFIG, 'w') as configfile:
                config.write(configfile)
    
        if reboot_flag == 1:
            system('sync')
            print("p900upgrade: system reboot...")
            system('reboot')
            time.sleep(60)
    except:
        print('error write system config')
        pass    
    return HttpResponse(status = 204)

def set_pythonscript(request):
    new_setting = int(request.POST.get('setting'))
    try:
        setting_dict = {'ENABLE': 1, 'DISABLE': 0}
        config = ConfigParser()
        config.read(FILE_SYSTEM_CONFIG)
        old_setting = 0
    
        script_setting = config.get('SCRIPT', 'PythonScript')
        old_setting = setting_dict[script_setting]
        if new_setting != old_setting:
            config.set('SCRIPT', 'PythonScript', list(setting_dict.keys())[list(setting_dict.values()).index(new_setting)])
            with open(FILE_SYSTEM_CONFIG, 'w') as configfile:
                config.write(configfile)
    except:
        print('error write python script config')
        pass    
    return HttpResponse(status = 204)

#endregion


#region Module Configuration

def module_data(the_socket,timeout=2):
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
                total_data.append(recvdata)
                begin=time.time()
                #break
            else:
                time.sleep(0.1)
        except:
            pass
    return total_data


def module_config(request):
    #module1 = ModuleConfig.objects.filter(address__range = (1, 3)).order_by('address')      #P918
    #module2 = ModuleConfig.objects.filter(address__range = (4, 5)).order_by('address')      #P920
    #module3 = ModuleConfig.objects.filter(address__range = (6, 7)).order_by('address')      #P930
    #module4 = ModuleConfig.objects.filter(address__range = (26, 31)).order_by('address')    #P940

    module1 = ModuleConfig.objects.filter(address__range = (129, 135)).order_by('id')    # Reader modules
    module2 = ModuleConfig.objects.filter(address__range = (136, 143)).order_by('id')    # IO modules
    #all_model1 = ModuleConfig.objects.filter(model_no = 'P918').values('id', 'module_id')
    all_model1 = ModuleConfig.objects.filter(model_no__in = ['P918', 'P914']).values('id', 'module_id')
    all_model2 = ModuleConfig.objects.filter(model_no__in = ['P920', 'P930']).values('id', 'module_id')
    unregister_module1 = all_model1.filter(address = 0)
    unregister_module2 = all_model2.filter(address = 0)

    context = {
        'module1': module1,
        'module2': module2,
        'unregister_module1': unregister_module1,
        'unregister_module2': unregister_module2,
        'all_model1': all_model1,
        'all_model2': all_model2,
    }   

    return render(request, 'modules/module_config.html', context)


def scan_module(request):
    send_byte = [0x80, 0x06, 0x74, 0x01]  # 74H Scan slave module
    print("Scan module from webserver")
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)

    def clean_string(s):
        return ''.join(chr(x) for x in s if x != 0)

    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
        recvdata = module_data(sock_udp)
    
        ModuleConfig.objects.filter(address__range=[129, 143]).update(
            status=0, module_id='', is_isolate=0, bom_rev='', test_date='', serial_no='', model_no=''
        )
        ModuleConfig.objects.filter(address=0).delete()

        modules = []

        for i in range(len(recvdata)):
            address = int(recvdata[i][49])
            status = int(recvdata[i][50])
            module_id = ''.join(list(reversed([x.zfill(2) for x in [format(x, 'x') for x in list(recvdata[i][6:22])]]))).upper()
            is_isolate = int(recvdata[i][51])
            bom_rev = clean_string(recvdata[i][35:40])
            test_date = clean_string(recvdata[i][40:48])
            serial_no = clean_string(recvdata[i][26:35])
            model_no = clean_string(recvdata[i][22:26])

            if address:
                obj, created = ModuleConfig.objects.update_or_create(
                    address=address,
                    defaults={
                        'status': status,
                        'module_id': module_id,
                        'is_isolate': is_isolate,
                        'bom_rev': bom_rev,
                        'test_date': test_date,
                        'serial_no': serial_no,
                        'model_no': model_no
                    }
                )
            else:
                obj = ModuleConfig.objects.create(
                    id=ModuleConfig.objects.count() + 1,
                    address=address,
                    status=status,
                    module_id=module_id,
                    is_isolate=is_isolate,
                    bom_rev=bom_rev,
                    test_date=test_date,
                    serial_no=serial_no,
                    model_no=model_no
                )

            modules.append({
                'id': obj.id,
                'address': address,
                'model_no': model_no,
                'status': status,
                'module_id': module_id,
                'description': obj.description if address else '',
                'is_isolate': is_isolate
            })

        sock_udp.close()
        request.session['modules'] = modules
        return HttpResponse(json.dumps(modules), content_type="application/json")
    except Exception as e:
        print(f"Error: {e}")
        return HttpResponse(status=204)


def module_status(request, pk):
    module = get_object_or_404(ModuleConfig, pk=pk)

    status = []

    send_byte = [0x80, 0x07, 0x74, 0x05, module.address] if module.address else [0x80, 0x06, 0x74, 0x01] # 74H Scan slave module
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)

    try:          
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
        recvdata = module_data(sock_udp)
        

        for i in range(len(recvdata)):
            uid_range = recvdata[i][4:20] if module.address else recvdata[i][6:22]
            module_id = ''.join(list(reversed([x.zfill(2) for x in [format(x,'x') for x in list(uid_range)]]))).upper()
            if module.module_id == module_id:
                online_status = int(recvdata[i][48]) if module.address else int(recvdata[i][50])
                status.append(online_status)
                module.status = online_status
                module.save()
            else:
                pass
        sock_udp.close()
    except Exception as e:
        return HttpResponse(status=204)

    return HttpResponse(json.dumps(status[0]), content_type="application/json")


def module_details(request, pk):
    module = get_object_or_404(ModuleConfig, pk = pk)
    title = '{0}\'s Details'.format(module.module_id) if module.module_id else ''

    context = {
        'module': module,
        'title': title,
    }
    return render(request, "modules/module_details.html", context)


def update_module(request):

    modules = json.loads(request.POST.get('modules'))
    modules_id = [m['module_id'] for m in modules]
    if len(modules_id) != len(set(modules_id)):
        return HttpResponse(status = 204)
    else:
        for i in modules:
            m = ModuleConfig.objects.get(module_id = i['module_id'])
            i.update({'status':m.status, 'bom_rev': m.bom_rev, 'test_date':m.test_date, 'serial_no':m.serial_no, 'model_no':m.model_no})
        #print(modules)
        unregister_modules = list(ModuleConfig.objects.exclude(module_id__in = modules_id).exclude(module_id = '').values())
        ModuleConfig.objects.filter(address__range = [129, 143]).update(status = 0, module_id = '', is_isolate = 0, description = '', bom_rev = '', test_date = '', serial_no = '', model_no = '')
        ModuleConfig.objects.filter(address = 0).delete()
        for i in modules:
            #ModuleConfig.objects.filter(id = i['id']).update(status=i['status'], module_id=i['module_id'], is_isolate=i['is_isolate'], bom_rev=i['bom_rev'], test_date=i['test_date'], serial_no=i['serial_no'], model_no=i['model_no'])
            ModuleConfig.objects.filter(id = i['id']).update(status=i['status'], module_id=i['module_id'], is_isolate=i['is_isolate'], bom_rev=i['bom_rev'], test_date=i['test_date'], serial_no=i['serial_no'], model_no=i['model_no'], description=i['description'])
        for i in unregister_modules:
            ModuleConfig.objects.create(id=ModuleConfig.objects.count()+1, address=0, status=i['status'], module_id=i['module_id'], is_isolate=i['is_isolate'], bom_rev=i['bom_rev'], test_date=i['test_date'], serial_no=i['serial_no'], model_no=i['model_no'])

        #print(unregister_modules)
        all_modules = list(ModuleConfig.objects.exclude(module_id='').values())
        #print(all_modules)
        try:
            sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

            for i in range(len(all_modules)):
                module_id = all_modules[i]['module_id']
                is_isolate = all_modules[i]['is_isolate'] if all_modules[i]['is_isolate'] else 0
                send_byte = [0x80, 0x1A, 0x74, 0x03, len(all_modules), i+1] + list(reversed([int(module_id[i:i+2], 16) for i in range(0, len(module_id), 2)])) + [all_modules[i]['address'], is_isolate]
                #print(send_byte)
                send_byte = calc_checksum(send_byte)
                send_byte = bytearray(send_byte)  
                sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
            sock_udp.close()
        except:
            pass
            
        readControllerType()
        return HttpResponse(json.dumps(list(ModuleConfig.objects.exclude(module_id='').values())), content_type = "application/json")

    #try:
    #    sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    #    for m in modules:
    #        #ModuleConfig.objects.filter(id = int(m['id'])).update(description = m['description'], is_isolate = is_isolate, register_module_id = m['module_id'])
    #        is_isolate = 0 if m['is_isolate'] in ['None', '0'] else int(m['is_isolate'])

    #        send_byte = [0x80, 0x1A, 0x74, 0x03, len(modules), m['id'], m['address'], is_isolate] # 74H Scan slave module
    #        module_id = [i+j for i,j in zip(m['module_id'][::2], m['module_id'][1::2])]
    #        send_byte[6:6] = module_id
    #        send_byte = calc_checksum(send_byte)
    #        send_byte = bytearray(send_byte)

    #        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))

    #        ModuleConfig.objects.filter(id = int(m['id'])).update(description = m['description'])
            
    #    sock_udp.close()

    #    return HttpResponse(status = 204)
    #except:
    #    return HttpResponse(status = 200)


@permission_required('hardware.delete_moduleconfig', raise_exception = True)
def delete_module(request, pk):
    #modules = get_object_or_404(ModuleConfig, pk = pk)
    ModuleConfig.objects.filter(id = pk).update(status = 0, module_id = '', is_isolate = 0, description = '', bom_rev = '', test_date = '', serial_no = '', model_no = '')
    #modules.delete()
    #update data
    all_modules = list(ModuleConfig.objects.exclude(module_id='').values())
    #print(all_modules)
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        for i in range(len(all_modules)):
            module_id = all_modules[i]['module_id']
            is_isolate = all_modules[i]['is_isolate'] if all_modules[i]['is_isolate'] else 0
            send_byte = [0x80, 0x1A, 0x74, 0x03, len(all_modules), i+1] + list(reversed([int(module_id[i:i+2], 16) for i in range(0, len(module_id), 2)])) + [all_modules[i]['address'], is_isolate]
            #print(send_byte)
            send_byte = calc_checksum(send_byte)
            send_byte = bytearray(send_byte)  
            sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
            sock_udp.close()
    except:
        pass
    readControllerType()
    #log_deletion(request, modules)
    return redirect('hardware:module_config')

#endregion


#region Unused

#@permission_required('hardware.view_devicereaders', raise_exception = True)
#@permission_required('hardware.view_deviceinputs', raise_exception = True)
#@permission_required('hardware.view_deviceoutputs', raise_exception = True)
#def controller_index(request):
#    inputs = DeviceInputs.objects.all().order_by('id')
#    outputs = DeviceOutputs.objects.all().order_by('id')
#    readers = DeviceReaders.objects.all().order_by('id')
#    special_group = ControllerGroups.objects.filter(group_id__range = (51, 54))
#    groups = ControllerGroups.objects.exclude(group_id__range = (51, 54))
#    lift_output = LiftControllerOutputs.objects.all().order_by('reader_id')
#    event_action = EventAction.objects.all()
#    context = {
#        'inputs': inputs,
#        'outputs': outputs,
#        'readers': readers,
#        'groups': groups,
#        'special_group': special_group,
#        'lift_output': lift_output,
#        'event_action': event_action,
#    }
#    return render(request, "controller/index.html", context)

#@permission_required('hardware.view_devicereaders', raise_exception = True)
#@permission_required('hardware.view_deviceinputs', raise_exception = True)
#@permission_required('hardware.view_deviceoutputs', raise_exception = True)
#def controller_index(request):
#    special_group = []
#    groups = []
#    lift_output = []
#    event_action = []

#    readers=[]
#    inputs = []
#    outputs = []
##     special_group = ControllerGroups.objects.filter(group_id__range = (51, 54))
##     groups = ControllerGroups.objects.exclude(group_id__range = (51, 54))
##     lift_output = LiftControllerOutputs.objects.all().order_by('reader_id')
##     event_action = EventAction.objects.all()
    
#    try:
#        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
#    except socket.error:
#        print('Failed to create socket')
#        return HttpResponse(status = 204)
    
#    send_byte = [0x80, 0x07, 0x78, 0x53, 0x52] #Reader Status
#    send_byte = calc_checksum(send_byte)
#    send_byte = bytearray(send_byte)
    
#    try :          
#        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
#        recvdata = recv_timeout(sock_udp) 
        
#        for i in range(1,BOARD_READER+1):
#            name = DeviceReaders.objects.get(id = i).name 
#            status = int.from_bytes(recvdata[(4+i):(4+i)+1], 'big', signed=False)            
#            reader_mode = status & 0x07
#            reader_status = status & 0x78 
#            if status & 0x80:
#                reader_isolate = 'Isolate'
#            else:
#                reader_isolate = 'Normal'                               
#            rdr_dict =  {'id':i,'name':name,'reader_status':reader_status,'reader_mode':reader_mode,'device_zone':i,'reader_isolate':reader_isolate}
#            readers.append(rdr_dict)
#    except:
#        pass
    
#    send_byte = [0x80, 0x07, 0x78, 0x53, 0x49] #Input Status
#    send_byte = calc_checksum(send_byte)
#    send_byte = bytearray(send_byte)
    
#    try :          
#        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
#        recvdata = recv_timeout(sock_udp) 
        
#        for i in range(1,BOARD_INPUT+1):
#            name = DeviceInputs.objects.get(id = i).name 
#            status = int.from_bytes(recvdata[(4+i):(4+i)+1], 'big', signed=False)                        
#            input_status = status & 0x2f 
#            if status & 0x40:
#                input_mode = 'ARM'
#            else:
#                input_mode = 'DISARM'            
#            if status & 0x80:
#                input_isolate = 'Isolate'      
#            else:
#                input_isolate = 'Normal'                            
#            input_dict =  {'id':i,'name':name,'input_status':input_status,'input_mode':input_mode,'device_zone':i,'input_isolate':input_isolate}
#            inputs.append(input_dict)
#    except:
#        pass
    
#    send_byte = [0x80, 0x07, 0x78, 0x53, 0x4F] #Output Status
#    send_byte = calc_checksum(send_byte)
#    send_byte = bytearray(send_byte)
    
#    try :          
#        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
#        recvdata = recv_timeout(sock_udp) 
        
#        for i in range(1,BOARD_OUTPUT+1):
#            name = DeviceOutputs.objects.get(id = i).name 
#            status = int.from_bytes(recvdata[(4+i):(4+i)+1], 'big', signed=False)                        
#            output_mode = status & 0x2f
#            if status & 0x40:
#                output_status = 1
#            else:
#                output_status = 0            
#            if status & 0x80:
#                output_isolate = 'Isolate'      
#            else:
#                output_isolate = 'Normal'                 
#            output_dict =  {'id':i,'name':name,'output_status':output_status,'output_mode':output_mode,'device_zone':i,'output_isolate':output_isolate}
#            outputs.append(output_dict)
#    except:
#        pass
    
#    context = {
#        'inputs': inputs,
#        'outputs': outputs,
#        'readers': readers,
#        'groups': groups,
#        'special_group': special_group,
#        'lift_output': lift_output,
#        'event_action': event_action,
#    }   
#    sock_udp.close()

#    return render(request, "controller/index.html", context)


#@permission_required('hardware.change_devicereaders', raise_exception = True)
#def arm_reader(request, pk):
#    online_ctrl = request.POST.get('online_ctrl')
#    print(online_ctrl)
#    online_status = {k: v for k, v in dict(DeviceReaders.online_choices).items() if v == online_ctrl}
#    DeviceReaders.objects.filter(pk = pk).update(reader_online_control = list(online_status.keys())[0], reader_update = 2)
#    #TO_DO: Record audit log
#    return HttpResponse(status = 204)

#@permission_required('hardware.change_deviceinputs', raise_exception = True)
#def arm_input(request, pk):
#    online_ctrl = request.POST.get('online_ctrl')
#    print(online_ctrl)
#    online_status = {k: v for k, v in dict(DeviceInputs.online_choices).items() if v == online_ctrl}
#    DeviceInputs.objects.filter(pk = pk).update(input_online_control = list(online_status.keys())[0], input_update = 2)
#    #TO_DO: Record audit log
#    return HttpResponse(status = 204)

#@permission_required('hardware.change_deviceoutputs', raise_exception = True)
#def arm_output(request, pk):
#    online_ctrl = request.POST.get('online_ctrl')
#    print(online_ctrl)
#    online_status = {k: v for k, v in dict(DeviceOutputs.outputstatus_choices).items() if v == online_ctrl}
#    DeviceOutputs.objects.filter(pk = pk).update(output_online_control = list(online_status.keys())[0], output_update = 2)
#    #TO_DO: Record audit log
#    return HttpResponse(status = 204)

#def arm_reader(request, pk):
#    device_reader = get_object_or_404(DeviceReaders, pk = pk)
#    title = "Arm Reader"
#    content = "Are you sure to change from %s?" %device_reader.reader_status
#    form = ArmReaderForm(request.POST or None, instance = device_reader)
#    if form.is_valid():
#        form.save()
#        return redirect('hardware:controller_index')
#    context = {
#        'form': form,
#        'title': title,
#        'content': content
#    }
#    return render(request, "controller/arm_reader.html", context)

#def arm_input(request, pk):
#    device_input = get_object_or_404(DeviceInputs, pk = pk)
#    title = "Arm Input"
#    content = "Are you sure to change from %s?" %device_input.input_status
#    form = ArmInputForm(request.POST or None, instance = device_input)
#    if form.is_valid():
#        form.save()
#        return redirect('hardware:controller_index')
#    context = {
#        'form': form,
#        'title': title,
#        'content': content
#    }
#    return render(request, "controller/arm_input.html", context)

#def arm_output(request, pk):
#    device_output = get_object_or_404(DeviceOutputs, pk = pk)
#    title = "Arm Input"
#    content = "Are you sure to change from %s?" %device_output.output_status
#    form = ArmOutputForm(request.POST or None, instance = device_output)
#    if form.is_valid():
#        form.save()
#        return redirect('hardware:controller_index')
#    context = {
#        'form': form,
#        'title': title,
#        'content': content
#    }
#    return render(request, "controller/arm_output.html", context)

#endregion


#region R385 settings

def r385_data(request, pk):
    message = R385config.objects.get(id = pk).device_message 
    mode = R385config.objects.get(id = pk).device_mode 
    keypad = R385config.objects.get(id = pk).device_keypad 
    data = {}  
    color = {}
    for i in range(1,17):
        try:   
            data[i]=R385Function.objects.get(device_zone = pk, fn_number = i).fn_data
            color[i]=R385Function.objects.get(device_zone = pk, fn_number = i).fn_color
        except:
            break
    #r385_function = R385Function.objects.filter(device_zone = pk, fn_number__range = (1, 15)).order_by('fn_number')
    r385info = {'mode':mode,'keypad':keypad, 'message':message, 'data':data, 'color':color}
    return HttpResponse(json.dumps(r385info), content_type='application/json')


def update_r385(request):
    local_message = ''
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)

    updateR385 = request.POST.getlist('updateR385[]')    
    rdr_no = int(updateR385[1])
    setting_value = 0
    function_number = 0
    setting_flag = int(updateR385[5])
    
    if setting_flag == 1:
        setting_value = int(updateR385[2])
        R385config.objects.filter(device_zone = rdr_no).update(device_mode = setting_value)      
    elif setting_flag == 2:
        setting_value = int(updateR385[2])
        R385config.objects.filter(device_zone = rdr_no).update(device_keypad = setting_value)        
    elif setting_flag == 3:
        R385config.objects.filter(device_zone = rdr_no).update(device_message = updateR385[2]) 
    elif setting_flag == 4:
        local_message = R385Default.objects.get(id = 1).message
        R385config.objects.filter(device_zone = rdr_no).update(device_message = local_message)       
    elif setting_flag == 5:
        for i in range(1,17):
            try:
                local_data = R385Default.objects.get(number = i).data
                local_color = R385Default.objects.get(number = i).color
                R385Function.objects.filter(device_zone = rdr_no, fn_number = i).update(fn_data = local_data, fn_color = local_color)
            except:
                break
    elif setting_flag == 6:
        function_number = int(updateR385[3])
        R385Function.objects.filter(device_zone = rdr_no, fn_number = function_number).update(fn_data = updateR385[2], fn_color = updateR385[4])   
    else:
        return HttpResponse(status = 204)
    device_zone_high_byte, device_zone_low_byte = split_high_low_byte(rdr_no)      
    send_byte = [0x80, 0x0B, 0x78, 0x55, 0x53, device_zone_high_byte, device_zone_low_byte, setting_flag, setting_value, function_number]
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
   
    try :          
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
        success = True
    except:
        pass
        success = False
    sock_udp.close()
    #return HttpResponse(status = 204)
    return JsonResponse({"success": success, "local_message": local_message}, safe=False)
    
def getAccessLimit(reader_id):
    if( reader_id < ACCESSLIMIT_MAX_SUM ):
        return settings_read(ACCESSLIMIT_FILE_NAME, reader_id, ACCESSLIMIT_INFO_BYTES)
    else:
        return ""


def setAccessLimit(reader_id, data):
    if( reader_id < ACCESSLIMIT_MAX_SUM ):
        return settings_write(ACCESSLIMIT_FILE_NAME, reader_id, ACCESSLIMIT_INFO_BYTES, data)
    else:
        return False
#endregion


#region firmware upgrade

@permission_required('hardware.change_firmware', raise_exception = True)
def firmware_upgrade(request):
    FirmwareFormSet = modelformset_factory(Firmware, form=FirmwareForm, extra=4)
    title = "Firmware Upgrade"
    oldFile = Firmware.objects.all()
    upgrade_msg = ""
    upgrade_error = ""
    if request.method == 'POST':
        formset = FirmwareFormSet(request.POST, request.FILES)
        if formset.is_valid():
            #delete old files
            for i in Firmware.objects.all():
                i.path.delete()
                i.delete()
            formset.save()
            
            #b4 reboot or upgrade, need to make sure file is valid
            upgrade_error = upgradeP900()
            
            #once valid, create file UpgradePending
            if upgrade_error == "":
                try:
                    os.mknod("/root/upload/UpgradePending")
                    upgrade_msg = "File uploaded successfully. P900 Upgrade will start after few seconds."
                except:
                    print('UpgradePending.txt file exists')
                  
            log_change(request, FirmwareForm, None, None)
            #return redirect('hardware:firmware_upgrade')
    else:
        data = {
            'form-TOTAL_FORMS': '4',
            'form-INITIAL_FORMS': '0',
            'form-MAX_NUM_FORMS': '4'
        }
        formset = FirmwareFormSet(data)
    
    context = {
        "title": title,
        #"form": form,
        "formset": formset,
        "upgrade_msg": upgrade_msg, 
        "upgrade_error": upgrade_error 
    }
    return render(request, "firmware/firmware_form.html", context)

def checkMD5(file, fileMD5):
    try:
        md5 = os.popen("md5sum -b " + file).readline()
        fd = open(fileMD5)
        md5ref = fd.readline()
        fd.close()
        if ( operator.eq(md5[0:31], md5ref[0:31]) ):
            return True
        else:
            return False
    except:
        return False   

def upgradeP900():
    is_master = False
    is_webserver = False
    is_master = False
    valid_master = False
    valid_webserver = False
    error_msg = ""
    
    if (os.path.isfile(FILE_P900Webserver) == True and os.path.isfile(FILE_P900WebserverMD5) == True):
        valid_webserver = checkMD5(FILE_P900Webserver, FILE_P900WebserverMD5)
        if valid_webserver:
            is_webserver = True
        else:
            error_msg = "P900 Upgrade Webserver fail: md5 doesn't match."
            return error_msg
             
    if (os.path.isfile(FILE_P900Master) == True and os.path.isfile(FILE_P900MasterMD5) == True):
        valid_master = checkMD5(FILE_P900Master, FILE_P900MasterMD5)
        if valid_master:
            is_master = True
        else:
            error_msg = "P900 Upgrade Master fail: md5 doesn't match."
            return error_msg
        
    if is_master == False and is_webserver == False:
        error_msg = "P900 Upgrade fail: Please upload both MD5 file and archive file, and ensure files' name are correct."
    
    return error_msg
        
#endregion

def export_reader_config(request):
    #readers=[]
    data = {}
    hardware_type = 'reader' #temp
    data[str(hardware_type)] = []
    url = ''
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    # 1: get device config
    if hardware_type == 'reader':
        send_byte = [0x80, 0x07, 0x78, 0x53, 0x52] #Reader Status
        total_device = DeviceReaders.objects.count()
   
        
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    try:
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
        recvdata = recv_timeout(sock_udp) 
        
        command = chr(recvdata[3])
        subcommand = chr(recvdata[4])
        
        # 2: create config file
        url = settings.MEDIA_ROOT + "/export_configuration/reader_configuration.json"
        if os.path.exists(url):
            os.remove(url)
            os.mknod(url)
        else:
            os.mknod(url)
        
        if hardware_type == 'reader':
            if command != 'S' or subcommand != 'R':
                return HttpResponse(status = 204)
            for i in range(1, total_device + 1):
                devicereader = DeviceReaders.objects.get(device_zone = i)
                status = int.from_bytes(recvdata[(4+i):(4+i)+1], 'big', signed=False)    
                
                # 2.0: get reader status
                reader_mode = status & 0x07
                reader_status = status & 0x78 
                reader_isolate = status & 0x80
                rdr_dict =  {'id':i,'name':devicereader.name,'reader_status':reader_status,'reader_mode':reader_mode,'device_zone':i,'reader_isolate':reader_isolate, 'is_active':devicereader.is_active}
                
                # 2.1: get details of reader
                send_byte_2 = [0x80, 0x09, 0x78, 0x45, 0x52, i] #Edit Reader
                send_byte_2 = calc_checksum(send_byte_2)
                send_byte_2 = bytearray(send_byte_2)
                
                sock_udp.sendto(send_byte_2, (UDPHOST, UDPPORT))         
                recvdata_2 = recv_timeout(sock_udp) 
                
                command = chr(recvdata_2[3])
                subcommand = chr(recvdata_2[4])
                if command != 'E' or subcommand != 'R':
                    return HttpResponse(status = 204)
                
                for k in range(3,21):
                    data_r = int.from_bytes(recvdata_2[(2+k):(2+k)+1], 'big', signed=False)                        
                    tmp_dict= {'value'+str(k):data_r}  
                    rdr_dict.update(tmp_dict)
                    #rdr_data.update(data_r)
                                            
                data_r = int.from_bytes(recvdata_2[23:25], 'big', signed=False)  
                tmp_dict= {'value'+str(21):data_r}  
                rdr_dict.update(tmp_dict)
                
                # 2.2 get details of access limit
                maxPinRetry = 3
                maxAccessDeniedBefReaderLock = 3
                secondsReaderLock = 30
                maximumInvalidPinBefCardIsolate = 3
                maximumAccessDeniedBefCardIsolate = 3
                data_rd = getAccessLimit(i - 1)
                
                if data_rd != "":
                    maxPinRetry = int(data_rd[0])
                    maxAccessDeniedBefReaderLock  = int(data_rd[1])
                    secondsReaderLock = int.from_bytes(data_rd[2:4], byteorder='little')
                    maximumInvalidPinBefCardIsolate = int(data_rd[4])
                    maximumAccessDeniedBefCardIsolate = int(data_rd[5])
            
                rdr_dict.update({'value27':maxPinRetry})
                rdr_dict.update({'value28':maxAccessDeniedBefReaderLock})
                rdr_dict.update({'value29':secondsReaderLock})
                #rdr_dict.update({'value29_1':int(secondsReaderLock//60)})
                #rdr_dict.update({'value29_2':int(secondsReaderLock%60)})
                rdr_dict.update({'value30':maximumInvalidPinBefCardIsolate})
                rdr_dict.update({'value31':maximumAccessDeniedBefCardIsolate})        
                
                #2.3 get event action data
                rdr_dict.update({'value32': devicereader.grant_eventact})
                rdr_dict.update({'value33': devicereader.deny_eventact})
                rdr_dict.update({'value34': devicereader.guard_tour_eventact})
                rdr_dict.update({'value35': devicereader.engineer_eventact})
                rdr_dict.update({'value36': devicereader.vip_eventact})
                rdr_dict.update({'value37': devicereader.management_eventact})
                rdr_dict.update({'value38': devicereader.dotl_eventact})
                rdr_dict.update({'value39': devicereader.door_force_eventact})
                rdr_dict.update({'value40': devicereader.dotl_restore_eventact})
                rdr_dict.update({'value41': devicereader.force_open_restore_eventact})
                
                #2.4 get reader R385 data
                r385config = R385config.objects.get(device_zone = i)
                message = r385config.device_message 
                mode = r385config.device_mode 
                keypad = r385config.device_keypad 
                r385 = {}  
                color = {}
                for k in range(1,17):
                    try:   
                        r385function = R385Function.objects.get(device_zone = i, fn_number = k)
                        r385[k] = r385function.fn_data
                        color[k] = r385function.fn_color
                    except:
                        break
    
                #r385info = {'mode':mode,'keypad':keypad, 'message':message, 'data':r385, 'color':color}
                rdr_dict.update({'mode': mode})
                rdr_dict.update({'keypad': keypad})
                rdr_dict.update({'message': message})
                rdr_dict.update({'color': color})
                rdr_dict.update({'r385': r385})
                
                data[str(hardware_type)].append(rdr_dict)
        sock_udp.close()
        
        # 3: write config into file
        with open(url, 'w') as outfile:  
            json.dump(data, outfile)
        

        print('FILE DOWNLOADED')
        
    except Exception as e:
        print(e)
        pass
    
    backup_log(request, url, 'Reader')
    #print(readers)
    # 4: system to auto download the file
    return HttpResponse(status = 204)
    
def import_config(request, hardware_type):
    title = "Import Configuration"
    form  = ImportConfigurationForm(request.POST or None, request.FILES or None)
    
    if form.is_valid():
        if hardware_type == 'reader':
            handle_reader_config(hardware_type, request.FILES['file'])
            return redirect('hardware:reader_index')
        elif hardware_type == 'input':
            handle_input_config(hardware_type, request.FILES['file'])
            return redirect('hardware:input_index')
        elif hardware_type == 'output':
            handle_output_config(hardware_type, request.FILES['file'])
            return redirect('hardware:output_index')
        elif hardware_type == 'module':
            handle_module_config(request.FILES['file'])
            return redirect('hardware:module_config')
        elif hardware_type == 'cardformat':
            handle_cardformat_config(request.FILES['file'])
            return redirect('hardware:cardformat_index')
        elif hardware_type == 'group':
            handle_group_config(request.FILES['file'])
            return redirect('hardware:eventact_index')
        elif hardware_type == 'eventact':    
            handle_eventact_config(request.FILES['file'])
            return redirect('hardware:eventact_index')
    context = {
        "title": title,
        "form": form,
        "type": hardware_type,
    }
    return render(request, "import/hardware_configuration_form.html", context)
    
def handle_reader_config(hardware_type, file):
    error = ''
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    try:
        data = file.read().decode('utf-8')
        jsonData = json.loads(data)
        for data in jsonData[str(hardware_type)]:
            if hardware_type == 'reader':
                # for each data, 1. update name, 2. update status(online_control), 3. update setting, 4. update access setting
                #print(data['name'])
                for i in range(3, 42): 
                    try:
                        datatemp = data['value' + str(i)]
                        if datatemp == '':
                            datatemp = 0
                        data['value' + str(i)]=int(datatemp)
                    except:
                        pass
                
                if data['value3'] <= 0 or data['value3'] > 2:
                    return false
                if data['value5'] < 0 or data['value5'] > 2:
                    return false
                if data['value6'] <= 0 or data['value6'] > 5:
                    return false
                if (data['value9'] <= data['value8']) or (data['value9'] >= data['value10']):
                    print("PreAlarm value should be in between unlock time and DOTL time")
                    return false
                if data['value14'] <= 0 or data['value14'] > 3:
                    return false
                if data['value16'] < 0 or data['value16'] > 3:
                    return false    
                if data['value18'] <= 0 or data['value18'] > 4:
                    return false
                
                if data['name'] != '':
                    # 1. update name
                    reader_obj = DeviceReaders.objects.filter(device_zone = data['id']).update(name = data['name'], is_active = data['is_active']) 
                    #controller_log(request, reader_obj)
                    
                    # 2. update config
                    apbresettime = data['value21']
                    apbresettime_msb, apbresettime_lsb = split_high_low_byte(apbresettime)
                    device_zone_high_byte, device_zone_low_byte = split_high_low_byte(data['id'])
                    
                    send_byte = [0x80, 0x1D, 0x78, 0x55, 0x52, device_zone_high_byte, device_zone_low_byte, data['value3'], data['value4'], data['value5'], 
                    data['value6'], data['value7'], data['value8'], data['value9'], data['value10'],data['value11'],
                    data['value12'], data['value13'], data['value14'], data['value15'], data['value16'], 0,
                    data['value18'], data['value19'], data['value20'], apbresettime_msb, apbresettime_lsb]
                    #print(send_byte)
                    send_byte = calc_checksum(send_byte)
                    send_byte = bytearray(send_byte)
                    
                    try :          
                        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
                        data_wr = bytearray(ACCESSLIMIT_INFO_BYTES)
                        data_wr[0] = data['value27']
                        data_wr[1] = data['value28']
                        data_wr[2:4] = data['value29'].to_bytes(2, byteorder='little')
                        data_wr[4] = data['value30']
                        data_wr[5] = data['value31']
                        data_wr[6] = 0
                        data_wr[7] = 0
                        #print(data_wr)
                        setAccessLimit(int(data['id']) - 1, data_wr)
                    except:
                        pass
                    
                    # update eventact
                    DeviceReaders.objects.filter(device_zone = data['id']).update(grant_eventact = data['value32'], 
                    deny_eventact = data['value33'], guard_tour_eventact = data['value34'], engineer_eventact = data['value35'], 
                    vip_eventact = data['value36'], management_eventact = data['value37'], dotl_eventact = data['value38'], 
                    door_force_eventact = data['value39'], dotl_restore_eventact = data['value40'], 
                    force_open_restore_eventact = data['value41'])
                    send_byte = [0x80, 0x11, 0x78, 0x55, 0x49, device_zone_high_byte, device_zone_low_byte,
                    data['value3'] if data['value3'] else 0,
                    data['value6'] if data['value6'] else 0,
                    data['value7'] if 'DisarmSchID' in locals() else 0, 0, 0, 0, 0, 0]
                    send_byte = calc_checksum(send_byte)
                    send_byte = bytearray(send_byte)
                    try :  
                        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
                    except:
                        pass    
                    
                    # update r385
                    R385config.objects.filter(device_zone = data['id']).update(device_mode = data['mode'], device_keypad = data['keypad'], device_message = data['message'])            
                    #print(data['message'])
                    r385 = data['r385']
                    color = data['color']
                    #print(r385)
                    #print(color)
                    for k in range(1,17):
                        try:
                            R385Function.objects.filter(device_zone = data['id'], fn_number = k).update(fn_data = r385[str(k)], fn_color = color[str(k)])
                        except Exception as e:
                            print('4th error:')
                            print(e)
                            pass
 
                    sock_udp.close()
    except Exception as e:
        error = e
        print(e)
        print('FILE CORRUPT')  
                      
    restore_log(request, file, 'Reader', str(error))

def export_input_config(request):
    data = {}
    hardware_type = 'input'
    data[str(hardware_type)] = []
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    # 1: get device config
    send_byte = [0x80, 0x07, 0x78, 0x53, 0x49] #Input Status
    total_device = DeviceInputs.objects.count()   
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    url = ''
    try:
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
        recvdata = recv_timeout(sock_udp) 
        command = chr(recvdata[3])
        subcommand = chr(recvdata[4])
        
        if command != 'S' or subcommand != 'I':
            return HttpResponse(status = 204)
            
        # 2: create config file
        url = settings.MEDIA_ROOT + "/export_configuration/input_configuration.json"
        if os.path.exists(url):
            os.remove(url)
            os.mknod(url)
        else:
            os.mknod(url)
        
        for i in range(1, total_device + 1): 
            deviceinput = DeviceInputs.objects.get(id = i)
            status = int.from_bytes(recvdata[(4+i):(4+i)+1], 'big', signed=False)   
            input_status = status & 0x2f 
                
            # 2.0: get input status
            if status & 0x40:
                input_mode = 'ARM'
            else:
                input_mode = 'DISARM'            
            
            if status & 0x80:
                input_isolate = 'Isolate'      
            else:
                input_isolate = 'Normal'
            input_dict =  {'id': i, 'name':deviceinput.name, 'input_status':input_status, 'input_mode':input_mode, 'device_zone':i, 'input_isolate':input_isolate, 'is_active':deviceinput.is_active}
            
            # 2.1: get details of input
            device_data = {}
            dev_no = int(i)
            device_zone_high_byte, device_zone_low_byte = split_high_low_byte(dev_no)
            send_byte = [0x80, 0x09, 0x78, 0x45, 0x49, device_zone_high_byte, device_zone_low_byte] #Edit Input
            send_byte = calc_checksum(send_byte)
            send_byte = bytearray(send_byte)
            
            try :          
                sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
                recvdata = recv_timeout(sock_udp) 
                #sock_udp.close()
                command = chr(recvdata[3])
                subcommand = chr(recvdata[4])
                if command != 'E' or subcommand != 'I':
                    return HttpResponse(status = 204)
            
            except Exception as e:
                pass
            
            for k in range(3, 8):
                data_temp = int.from_bytes(recvdata[(2+k):(2+k)+1], 'big', signed=False)
                tmp_dict= {'value'+str(k): str(data_temp)}
                input_dict.update(tmp_dict)
            
            input_temp = DeviceInputs.objects.get(device_zone = i)
            alarm_eventact = input_temp.alarm_eventact if input_temp.alarm_eventact else 0
            restore_eventact = input_temp.restore_eventact if input_temp.restore_eventact else 0
            fault_eventact = input_temp.fault_eventact if input_temp.fault_eventact else 0
            input_dict.update({'value8': str(alarm_eventact), 'value9': str(restore_eventact), 'value10': str(fault_eventact)})
            
            data[str(hardware_type)].append(input_dict)
        
        sock_udp.close()
        
        # 3: write config into file
        with open(url, 'w') as outfile:  
            json.dump(data, outfile)
        print('FILE DOWNLOADED')
        
    except Exception as e:
        print(e)
        pass
    backup_log(request, url, 'Input')
    return HttpResponse(status = 204)
    
def handle_input_config(hardware_type, file):
    error = ''
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    try:
        data = file.read().decode('utf-8')
        jsonData = json.loads(data)
        for data in jsonData[str(hardware_type)]:
            if hardware_type == 'input':
                # for each data, 1. update name, 2. update status(online_control), 3. update setting, 4. update access setting
                #print(data['name'])
                for i in range(3,11): 
                    datatemp = data['value' + str(i)]
                    if datatemp == '':
                        datatemp = 0
                    data['value' + str(i)]=int(datatemp)
                
                if data['value3'] < 0 or data['value3'] > 3:
                    return false
                if data['value4'] < 0 or data['value4'] > 3:
                    return false
                if data['value5'] < 0 or data['value5'] > 64: #accessschedules id
                    return false  
                if data['value6'] < 0 or data['value6'] > 255:
                    return false
                if data['value7'] < 0 or data['value7'] > 2:
                    return false
                
                if data['name'] != '':
                    # 1. update name
                    input_obj = DeviceInputs.objects.filter(device_zone = data['id']).update(name = data['name'], is_active = data['is_active'])
                    #controller_log(request, input_obj)
                    #print(data['name'])
                    
                    # 2. update config
                    device_zone_high_byte, device_zone_low_byte = split_high_low_byte(data['id'])
                    send_byte = [0x80, 0x11, 0x78, 0x55, 0x49, device_zone_high_byte, device_zone_low_byte, data['value3'],
                    data['value4'], data['value5'], data['value6'], data['value7'], data['value8'], data['value9'], data['value10']]
                    
                    #print(send_byte)
                    send_byte = calc_checksum(send_byte)
                    send_byte = bytearray(send_byte)
                    
                    try:          
                        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
                    except:
                        pass
                    
                    #update eventact
                    DeviceInputs.objects.filter(device_zone = data['id']).update(alarm_eventact = data['value8'], restore_eventact = data['value9'], fault_eventact = data['value10'])
                    send_byte = [0x80, 0x11, 0x78, 0x55, 0x49, device_zone_high_byte, device_zone_low_byte,
                    data['value3'] if data['value3'] else 0,
                    data['value4'] if data['value4'] else 0,
                    data['value5'] if 'DisarmSchID' in locals() else 0,
                    data['value6'] if data['value6'] else 0,
                    data['value7'] if data['value7'] else 0, 
                    data['value8'] if data['value8'] else 0,
                    data['value9'] if data['value9'] else 0,
                    data['value10'] if data['value10'] else 0]
                    
                    send_byte = calc_checksum(send_byte)
                    send_byte = bytearray(send_byte)
                    sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
                    sock_udp.close()
    except Exception as e:
        error = e
        print(e)
        print('FILE CORRUPT')  
    restore_log(request, file, 'Input', str(error))    
    
def export_output_config(request):
    data = {}
    hardware_type = 'output'
    data[str(hardware_type)] = []
    url = ''
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    # 1: get device config
    send_byte = [0x80, 0x07, 0x78, 0x53, 0x4F] #Output Status
    total_device = DeviceOutputs.objects.count()   
    send_byte = calc_checksum(send_byte)
    send_byte = bytearray(send_byte)
    
    try:
        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
        recvdata = recv_timeout(sock_udp) 
        command = chr(recvdata[3])
        subcommand = chr(recvdata[4])
        
        if command != 'S' or subcommand != 'O':
            return HttpResponse(status = 204)
            
        # 2: create config file
        url = settings.MEDIA_ROOT + "/export_configuration/output_configuration.json"
        if os.path.exists(url):
            os.remove(url)
            os.mknod(url)
        else:
            os.mknod(url)
        
        for i in range(1, total_device + 1): 
            deviceoutput = DeviceOutputs.objects.get(id = i)
            status = int.from_bytes(recvdata[(4+i):(4+i)+1], 'big', signed=False)   
            output_mode = status & 0x2f 
                
            # 2.0: get output status
            if status & 0x40:
                output_status = 1
            else:
                output_status = 0            
            
            if status & 0x80:
                output_isolate = 'Isolate'      
            else:
                output_isolate = 'Normal'
            output_dict =  {'id': i, 'name':deviceoutput.name, 'output_status':output_status, 'output_mode':output_mode, 'device_zone':i, 'output_isolate':output_isolate, 'is_active':deviceoutput.is_active}
            
            # 2.1: get details of outpuy
            device_data = {}
            dev_no = int(i)
            device_zone_high_byte, device_zone_low_byte = split_high_low_byte(dev_no)
            send_byte = [0x80, 0x09, 0x78, 0x45, 0x4F, device_zone_high_byte, device_zone_low_byte] #Edit Status
            send_byte = calc_checksum(send_byte)
            send_byte = bytearray(send_byte)
            
            try :          
                sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
                recvdata = recv_timeout(sock_udp) 
                #sock_udp.close()
                command = chr(recvdata[3])
                subcommand = chr(recvdata[4])
                if command != 'E' or subcommand != 'O':
                    return HttpResponse(status = 204)
            
            except Exception as e:
                pass
            
            for k in range(3, 8):
                data_temp = int.from_bytes(recvdata[(2+k):(2+k)+1], 'big', signed=False)
                tmp_dict= {'value'+str(k): str(data_temp)}
                output_dict.update(tmp_dict)
                
            data[str(hardware_type)].append(output_dict)
        
        sock_udp.close()
        
        # 3: write config into file
        with open(url, 'w') as outfile:  
            json.dump(data, outfile)
        print('FILE DOWNLOADED')
        
    except Exception as e:
        print(e)
        pass
    
    backup_log(request, url, 'Output')
    return HttpResponse(status = 204)

def handle_output_config(hardware_type, file):
    error = ''
    try:
        sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except socket.error:
        print('Failed to create socket')
        return HttpResponse(status = 204)
    
    try:
        data = file.read().decode('utf-8')
        jsonData = json.loads(data)
        for data in jsonData[str(hardware_type)]:
            if hardware_type == 'output':
                # for each data, 1. update name, 2. update status(online_control), 3. update setting, 4. update access setting
                for i in range(3, 8): 
                    datatemp = data['value' + str(i)]
                    if datatemp == '':
                        datatemp = 0
                    data['value' + str(i)]=int(datatemp)
                
                if data['value3'] < 0 or data['value3'] > 2:
                    return false
                if data['value4'] < 0 or data['value4'] > 6:
                    return false
                if data['value5'] < 0 or data['value5'] > 255:
                    return false  
                if data['value6'] < 0 or data['value6'] > 255:
                    return false
                if data['value7'] < 0 or data['value7'] > 255:
                    return false
                
                if data['name'] != '':
                    # 1. update name
                    input_obj = DeviceOutputs.objects.filter(device_zone = data['id']).update(name = data['name'], is_active = data['is_active'])
                    #controller_log(request, output_obj)
                    #print(data['name'])
                    
                    # 2. update config
                    device_zone_high_byte, device_zone_low_byte = split_high_low_byte(data['id'])
                    send_byte = [0x80, 0x0E, 0x78, 0x55, 0x4F, device_zone_high_byte, device_zone_low_byte, data['value3'],
                    data['value4'], data['value7'], data['value5'], data['value6']]
                    
                    #print(send_byte)
                    send_byte = calc_checksum(send_byte)
                    send_byte = bytearray(send_byte)
                    
                    try:          
                        sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
                    except:
                        pass
                        
                    sock_udp.close()
    except Exception as e:
        error = e
        print(e)
        print('FILE CORRUPT')  
    restore_log(request, file, 'Output', str(error))
      
def export_module_config(request):
    print('EXPORT MODULE')
    data = {}
    hardware_type = 'module'
    data[str(hardware_type)] = []
    url = ''
    
    try:
        # 1: create config file
        url = settings.MEDIA_ROOT + "/export_configuration/module_configuration.json"
        if os.path.exists(url):
            os.remove(url)
            os.mknod(url)
        else:
            os.mknod(url)
            
        all_module = ModuleConfig.objects.all().values()
        #for i in range(1, total_device + 1): 
        for a in all_module:
            data[str(hardware_type)].append(a)
        
        #print(data)
        # 2: write config into file
        with open(url, 'w') as outfile:  
            json.dump(data, outfile)
        print('FILE DOWNLOADED')
        
    except Exception as e:
        print(e)
        pass
    
    backup_log(request, url, 'Module')
    return HttpResponse(status = 204)
    
def handle_module_config(file): 
    error = ''
    try:
        data = file.read().decode('utf-8')
        jsonData = json.loads(data)
        modules = jsonData[str('module')]
        modules_id = [m['module_id'] for m in modules]
        #print(modules_id)
        if len(modules_id) != len(set(modules_id)):
            return HttpResponse(status = 204)
        else:
            unregister_modules = list(ModuleConfig.objects.exclude(module_id__in = modules_id).exclude(module_id = '').values())
            ModuleConfig.objects.filter(address__range = [129, 143]).update(status = 0, module_id = '', is_isolate = 0, description = '', bom_rev = '', test_date = '', serial_no = '', model_no = '')
            ModuleConfig.objects.filter(address = 0).delete()
            
            #print(modules)
            #print(unregister_modules)
            for i in modules:
                ModuleConfig.objects.filter(id = i['id']).update(status=i['status'], module_id=i['module_id'], is_isolate=i['is_isolate'], bom_rev=i['bom_rev'], test_date=i['test_date'], serial_no=i['serial_no'], model_no=i['model_no'], description=i['description'])
                #print('update module')
                
            for i in unregister_modules:
                ModuleConfig.objects.create(id=ModuleConfig.objects.count()+1, address=0, status=i['status'], module_id=i['module_id'], is_isolate=i['is_isolate'], bom_rev=i['bom_rev'], test_date=i['test_date'], serial_no=i['serial_no'], model_no=i['model_no'])
                #print('create module')
            all_modules = list(ModuleConfig.objects.exclude(module_id='').values())
            try:
                sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                for i in range(len(all_modules)):
                    module_id = all_modules[i]['module_id']
                    is_isolate = all_modules[i]['is_isolate'] if all_modules[i]['is_isolate'] else 0
                    send_byte = [0x80, 0x1A, 0x74, 0x03, len(all_modules), i+1] + list(reversed([int(module_id[i:i+2], 16) for i in range(0, len(module_id), 2)])) + [all_modules[i]['address'], is_isolate]
                    send_byte = calc_checksum(send_byte)
                    send_byte = bytearray(send_byte)  
                    sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))         
                sock_udp.close()
            except:
                pass
    
    except Exception as e:
        error = e
        print(e)
        print('FILE CORRUPT')  
    restore_log(request, file, 'Module', str(error))
    
def export_cardformat_config(request):
    print('EXPORT CARDFORMAT')
    data = {}
    hardware_type = 'cardformat'
    data[str(hardware_type)] = []
    url = ''
    try:
        # 1: create config file
        url = settings.MEDIA_ROOT + "/export_configuration/cardformat_configuration.json"
        if os.path.exists(url):
            os.remove(url)
            os.mknod(url)
        else:
            os.mknod(url)
            
        all_format = CardFormat.objects.all().values()
         
        for a in all_format:
            data[str(hardware_type)].append(a)
        
        #print(data)
        # 2: write config into file
        with open(url, 'w') as outfile:  
            json.dump(data, outfile)
        print('FILE DOWNLOADED')
        
    except Exception as e:
        print(e)
        pass
    
    backup_log(request, url, 'CardFormat')
    return HttpResponse(status = 204)


def handle_cardformat_config(file): 
    error = ''
    try:
        print('IMPORT CARDFORMAT');
        data = file.read().decode('utf-8')
        jsonData = json.loads(data)
        cardformat = jsonData[str('cardformat')]
        cardformat_id = [m['card_format_id'] for m in cardformat]
        
        if len(cardformat_id) != len(set(cardformat_id)):
            return HttpResponse(status = 204)
        else:
            for i in cardformat:
                CardFormat.objects.update_or_create(card_format_id = i['card_format_id'], defaults = {'description': i['description'], 'card_format_type': i['card_format_type'],
                'id_data_length': i['id_data_length'], 'start_parity': i['start_parity'], 'end_parity': i['end_parity'], 'site_code_start': i['site_code_start'],'site_code_length': i['site_code_length'],
                'card_id_start': i['card_id_start'], 'card_id_length': i['card_id_length'], 'is_selected':i['is_selected']})
            
    except Exception as e:
        error = e
        print(e)
        print('FILE CORRUPT')  
    restore_log(request, file, 'CardFormat', str(error))

def export_group_config(request):
    print('EXPORT GROUP')
    data = {}
    data['group'] = []
    url = ''
    try:
        # 1: create config file
        url = settings.MEDIA_ROOT + "/export_configuration/group_configuration.json"
        if os.path.exists(url):
            os.remove(url)
            os.mknod(url)
        else:
            os.mknod(url)
            
        all_group = ControllerGroups.objects.all().values()
        #print(all_group)
        for a in all_group:
            controller_grp = ControllerGroups.objects.get(group_id = a['group_id'])
            readers = controller_grp.reader_id.all().values_list('device_zone', flat = True)
            inputs = controller_grp.input_id.all().values_list('device_zone', flat = True)
            outputs = controller_grp.output_id.all().values_list('device_zone', flat = True)    
            a['readers'] = [int(x) for x in readers]
            a['inputs'] = [int(x) for x in inputs]
            a['outputs'] = [int(x) for x in outputs]
            data['group'].append(a)
        
        #print(data)
        # 2: write config into file
        with open(url, 'w') as outfile:  
            json.dump(data, outfile)
        print('FILE DOWNLOADED')
        
    except Exception as e:
        print(e)
        pass
    
    backup_log(request, url, 'Group')
    return HttpResponse(status = 204)
 
def handle_group_config(file): 
    error = ''
    try:
        print('IMPORT GROUP');
        # for now, when import group setting, system will not delete the old data inside bin file
        data = file.read().decode('utf-8')
        jsonData = json.loads(data)
        group = jsonData[str('group')]
        group_id = [m['group_id'] for m in group]
        
        if len(group_id) != len(set(group_id)):
            return HttpResponse(status = 204)
        else:
            ControllerGroups.objects.exclude(group_id__range = (51, 54)).delete()
            ControllerGroups.output_id.through.objects.all().delete() 
            ControllerGroups.input_id.through.objects.all().delete()
            ControllerGroups.reader_id.through.objects.all().delete()     
            
            for i in group:
                #ControllerGroups.objects.update_or_create(group_id = i['group_id'], defaults = {'description': i['description'], 'name': i['name']})
                try:
                    #group_obj = ControllerGroups.objects.get(group_id = i['group_id'])
                    group_obj = ControllerGroups.objects.filter(group_id = i['group_id']).update(name = i['name'], description = i['description'])
                except:
                    group_obj = ControllerGroups(group_id = i['group_id'], name = i['name'], description = i['description'])
                
                group_obj.save()
                
                #if i['readers']:
                #    readers = DeviceReaders.objects.filter(device_zone__in = i['readers'])
                #    ControllerGroups.objects.filter(group_id = i['group_id']).update(reader_id = readers)
                #if i['inputs']:
                #    inputs = DeviceInputs.objects.filter(device_zone__in = i['inputs'])
                #    ControllerGroups.objects.filter(group_id = i['group_id']).update(input_id = inputs)
                #if i['outputs']:
                #    outputs = DeviceOutputs.objects.filter(device_zone__in = i['outputs'])
                #    ControllerGroups.objects.filter(group_id = i['group_id']).update(output_id = outputs)    
                
                for r in i['readers']:
                    group_obj.reader_id.add(r)
                for n in i['inputs']:
                    group_obj.input_id.add(n)
                for m in i['outputs']:
                    group_obj.output_id.add(m)
                    
                groups_command(i['group_id'])
            
    except Exception as e:
        error = e
        print(e)
        print('FILE CORRUPT')  
    restore_log(request, file, 'Group', str(error))
        
def export_eventact_config(request):
    print('EXPORT EVENTACTION')
    data = {}
    data['eventaction'] = []
    url = ''
    try:
        # 1: create config file
        url = settings.MEDIA_ROOT + "/export_configuration/eventaction_configuration.json"
        if os.path.exists(url):
            os.remove(url)
            os.mknod(url)
        else:
            os.mknod(url)
            
        all_eventact = EventAction.objects.all().values()
        #print(all_eventact)
        for a in all_eventact:
            a['group_id_id'] =  ControllerGroups.objects.get(id = a['group_id_id']).group_id   
            data['eventaction'].append(a)
        
        #print(data)
        # 2: write config into file
        with open(url, 'w') as outfile:  
            json.dump(data, outfile)
        print('FILE DOWNLOADED')
        
    except Exception as e:
        print(e)
        pass
    backup_log(request, url, 'EventAction')
    return HttpResponse(status = 204)

def handle_eventact_config(file): 
    error = ''
    try:
        print('IMPORT EVENTACTION');
        # for now, when import group setting, system will not delete the old data inside bin file
        data = file.read().decode('utf-8')
        jsonData = json.loads(data)
        eventact = jsonData[str('eventaction')]
        eventact_id = [m['event_action_id'] for m in eventact]
        
        if len(eventact_id) != len(set(eventact_id)):
            return HttpResponse(status = 204)
        else:
            EventAction.objects.all().delete()
             
            
            for i in eventact:
                group_id = ControllerGroups.objects.get(group_id = i['group_id_id']).id    
                #EventAction.objects.update_or_create(event_action_id = i['event_action_id'], defaults = {'reader_command': i['reader_command'],
                #'input_command': i['input_command'], 'output_command': i['ouput_command'], 'group_id': group_id})
                
                eventact_obj = EventAction(event_action_id = i['event_action_id'], name = i['name'], reader_command = i['reader_command'], input_command = i['input_command'],
                output_command = i['output_command'], group_id_id = group_id, send_host_event = False, send_terminal_event = False)
                eventact_obj.save()
         
                eventact_command(eventact_obj)
            
    except Exception as e:
        error = e
        print(e)
        print('FILE CORRUPT')
    restore_log(request, file, 'EventAction', str(error))
          
readControllerType()


class CaseSensitiveConfigParser(ConfigParser):
    def optionxform(self, optionstr):
        return optionstr


def update_system_config_file(filename, section, option, value):
    config = CaseSensitiveConfigParser()
    config.read(filename)
    config.set(section, option, value)

    with open(filename, "w") as f:
        config.write(f)
