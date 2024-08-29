# Create your views here.
from django.shortcuts import get_object_or_404, render, redirect, HttpResponse
from general.models import EventType
from django.contrib.auth.decorators import permission_required
from os import path
from django.conf import settings
from django.utils import timezone

### api rest_framework
from rest_framework import viewsets
from .serializers import EventTypeSerializer, DeviceReadersSerializer
from rest_framework.permissions import BasePermission
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

import json
from psycopg2._json import json
import socket, subprocess, time
from time import strftime, gmtime, time
from monitoring.views import recv_timeout, calc_checksum, split_device_zone
from script.forms import ScriptForm
from script.models import Script, Safelist, CardReader, Transaction, DestinatedReader
from hardware.models import DeviceInputs, DeviceOutputs, DeviceReaders
from report.audit_log import log_addition, log_change, log_deletion, controller_log, script_log, api_log
from monitoring.models import Event, Alarm
from cardholder.models import CardholderCard, Cardholder, Department
from django.forms.models import model_to_dict
from django.core import serializers
from setting.settings import settings_write, settings_read
from datetime import datetime, timedelta

# test only cmh
from report.models import AuditLog, AuditDetails
# test end cmh
from pathlib import Path

import pytz
import globals
import requests
from requests.auth import HTTPBasicAuth

UDPHOST = 'localhost'
UDPPORT = 50001
ACCESSLIMIT_FILE_NAME = "/root/settings/accessLimit.bin"
ACCESSLIMIT_MAX_SUM = 64
ACCESSLIMIT_INFO_BYTES = 8
WEB_API_DICTIONARY = {"device_status": "devicestatus", "device_online_control": "onlinecontrol",
                      "device_last_event": "lastevent", "create_event": "addevent",
                      "create_cardreader_data": "addcardreader", "check_cardreader_data": "checkcardreader",
                      "add_transaction": "addtransaction",
                      "check_destinated_reader": "destinatedreader", "check_transaction": "checktransaction",
                      "get_device_setting": "readersetting"}


# Check Safelist
class SafelistPermission(BasePermission):
    def has_permission(self, request, view):
        remote_addr = request.META['REMOTE_ADDR']
        eth0addr = get_host()  # get local IP address
        if eth0addr != '':
            if remote_addr == eth0addr:
                return True
        safelist = Safelist.objects.filter(ip_addr=remote_addr).exists()
        # only IP address listed in Safelist will get permission to access the Web API
        if safelist:
            return True
        return False


def get_host():
    eth0addr = ''
    try:
        with open('/etc/network/interfaces') as infile:
            for line in infile:
                if line.strip():
                    words = line.split()
                    if words[0] == 'address':
                        eth0addr = words[1]
    except:
        print("Unable to get host info")
    return (eth0addr)


#### START Web API region ####    

## 1. Get current device statue
class DeviceStatusView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        print('GET DEVICE STATUS VIEW')
        board_input_config = DeviceInputs.objects.filter(is_active=True).order_by('id')
        board_output_config = DeviceOutputs.objects.filter(is_active=True).order_by('id')
        board_reader_config = DeviceReaders.objects.filter(is_active=True).order_by('id')
        # board_config = readControllerType()
        # BOARD_INPUT = DeviceInputs.objects.count()
        print('reader count:', DeviceReaders.objects.count())
        print('input count:', DeviceInputs.objects.count())
        print('output count:', DeviceOutputs.objects.count())
        inputs = []
        outputs = []
        readers = []
        dev_status = ''
        dev_isolate = ''
        data = request.data
        print(data)
        types = data[0]['device_type']
        if types != "controller":
            pk = data[0]['device_zone']
            print('pk: ', pk)

        print('types: ', types)

        try:
            sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        except socket.error:
            print('Failed to create socket')
            return HttpResponse(status=204)
        if types == 'reader':
            send_byte = [0x80, 0x07, 0x78, 0x53, 0x52]  # Reader Status
        elif types == 'input':
            send_byte = [0x80, 0x07, 0x78, 0x53, 0x49]  # Input Status
        elif types == 'output':
            send_byte = [0x80, 0x07, 0x78, 0x53, 0x4F]  # Output Status
        else:
            send_byte = [0x80, 0x07, 0x78, 0x53, 0x4F]  # Controller Status

        send_byte = calc_checksum(send_byte)
        send_byte = bytearray(send_byte)

        try:
            sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
            recvdata = recv_timeout(sock_udp)

            if types != 'controller':
                command = chr(recvdata[3])
                subcommand = chr(recvdata[4])
                print('command', command)
                print('subcommand', subcommand)

                # if command != 'S' or subcommand != 'I':
                if command != 'S':
                    return HttpResponse(status=204)

                # print(recvdata)
                status_i = int.from_bytes(recvdata[(4 + int(pk)):(4 + int(pk)) + 1], 'big', signed=False)
                print(status_i)

                if types == 'reader':
                    status_desc = {8: 'arm', 16: 'disarm', 32: 'unlock', 64: 'lock'}
                    device_status = status_i & 0x78
                    dev_status = status_desc[device_status]
                    print('reader dev_status:', dev_status)
                elif types == 'input':
                    if status_i & 0x40:
                        dev_status = 'arm'
                    else:
                        dev_status = 'disarm'

                    input_status = 'error'
                    if status_i & 0x03 == 1:
                        input_status = 'deactivated'
                    elif status_i & 0x03 == 2:
                        input_status = 'activated'
                    print('input mode: %s  input status: %s' % (dev_status, input_status))

                elif types == 'output':
                    if status_i & 0x40:
                        dev_status = 'activated'
                    else:
                        dev_status = 'deactivated'
                    print('output dev_status:', dev_status)

                if status_i & 0x80:
                    dev_isolate = 'isolate'
                else:
                    dev_isolate = 'normal'
                print('dev_isolate: ', dev_isolate)

                if types == 'input':
                    result = {'device_status': dev_status, 'input_status': input_status, 'device_isolate': dev_isolate}
                else:
                    result = {'device_status': dev_status, 'device_isolate': dev_isolate}
            else:
                if  data[0]['action'] == 'rd_int':
                    global_var = 12345678
                    print('read gv')
                else:
                    global_var = "abcdefg"
                    print('write gv')

                dev_status = global_var
                dev_isolate = 'NA'

                result = {'global_var': global_var}

            api_log(request, 'api/devicestatus', data, 'Post',
                    {'device_status': dev_status, 'device_isolate': dev_isolate, 'status_code': status.HTTP_200_OK,
                     'counter': globals.COUNTER})
            return Response(
                {'result': result, 'status_code': status.HTTP_200_OK, 'message': 'Successfully get device status'})
        except:
            print("ERROR DEVICE STATUS VIEW")
            api_log(request, 'api/devicestatus', data, 'Post',
                    {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'counter': globals.COUNTER})
            return Response(
                {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'message': 'Error get device status'})


## 2. Device online control
class DeviceOnlineControlView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        print('DEVICE ONLINE CONTROL VIEW')
        data = request.data

        try:
            for x in data:
                online_ctrl = x['online_control']
                device_type = x['device_type']
                if device_type == 'controller':
                    if online_ctrl == 'write str':
                        message = x['message']
                        print('message', message)
                    elif online_ctrl == 'write int':
                        message = x['message']
                        print('message', message)
                else:
                    device_zone = x['device_zone']
                    device_zone_high_byte, device_zone_low_byte = split_device_zone(device_zone)

                send_byte = []

                if device_type == 'reader':
                    if online_ctrl == 'unlock':
                        dev_status = 0x31
                    elif online_ctrl == 'lock':
                        dev_status = 0x32
                    elif online_ctrl == 'arm':
                        dev_status = 0x33
                    elif online_ctrl == 'access granted':
                        dev_status = 0x34
                    elif online_ctrl == 'disarm':
                        dev_status = 0x35
                    else:
                        dev_status = 0
                    send_byte = [0x80, 0x0A, 0x78, 0x41, 0x52, device_zone_high_byte, device_zone_low_byte, dev_status]
                elif device_type == 'input':
                    if online_ctrl == 'arm':
                        dev_status = 1
                    elif online_ctrl == 'disarm':
                        dev_status = 2
                    else:
                        dev_status = 0
                    send_byte = [0x80, 0x0A, 0x78, 0x41, 0x49, device_zone_high_byte, device_zone_low_byte, dev_status]
                elif device_type == 'output':
                    if online_ctrl == 'activated':
                        dev_status = 1
                    else:
                        dev_status = 0
                    send_byte = [0x80, 0x0A, 0x78, 0x41, 0x4F, device_zone_high_byte, device_zone_low_byte, dev_status]

                send_byte = calc_checksum(send_byte)
                send_byte = bytearray(send_byte)
                sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
                sock_udp.close()

            api_log(request, 'api/onlinecontrol', data, 'Post',
                    {'status_code': status.HTTP_200_OK, 'counter': globals.COUNTER})
            return Response({'status_code': status.HTTP_200_OK, 'message': 'Successful online control'})
        except Exception as e:
            print('ERROR DEVICE ONLINE CONTROL:')
            print(e)
            api_log(request, 'api/onlinecontrol', data, 'Post',
                    {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'counter': globals.COUNTER})
            return Response({'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'message': 'Error online control'})


## 3. Get device last event
class DeviceLastEventView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        print('DEVICE LAST EVENT VIEW')
        # logger.info('START DEVICE LAST EVENT')
        data = request.data
        try:
            prev_sec = data[0]['prev_sec']
        except:
            prev_sec = 0

        try:
            types = data[0]['device_type']
            device_id = data[0]['device_zone']
            event_id = data[0]['event_id']
            device_type = {'reader': 1, 'input': 2, 'output': 3, 'slave_reader': 4, 'card': 5}

            print('++++++++++++++++++++++++++++')
            utc = pytz.utc
            time_now_utc = datetime.utcnow().replace(tzinfo=utc)
            print('time now_utc', time_now_utc)
            time_threshold = time_now_utc - timedelta(seconds=prev_sec)
            print('time threshold', time_threshold)

            # time_now = time()
            # current_time = strftime("%Y-%m-%d %H:%M:%S", gmtime(time_now))
            # print('current time:', current_time)
            # adjusted_time = strftime("%Y-%m-%d %H:%M:%S", gmtime(time_now - prev_sec))
            # print('adjusted time:', adjusted_time)
            if prev_sec == 0:
                obj = Event.objects.filter(devicetype=device_type[types], deviceid=device_id).last()
            else:
                obj = Event.objects.filter(devicetype=device_type[types], deviceid=device_id,
                                           event_time__gte=time_threshold).last()
            if not obj:
                event = {}
                api_log(request, 'api/lastevent', data, 'Post',
                        {'event': event, 'status_code': status.HTTP_200_OK, 'counter': globals.COUNTER})
                # test only cmh
                # obj = AuditLog.objects.all().last()
                # ag_counter = model_to_dict(obj)
                # print("+++ Audit log:", ag_counter)

                # obj = AuditDetails.objects.all().last()
                # ag_counter = model_to_dict(obj)
                # print("--- Audit details:", ag_counter)
                # test end cmh
                return Response(
                    {'event': event, 'status_code': status.HTTP_200_OK, 'message': 'No event'})
            else:
                event = model_to_dict(obj)
                event['event_time'] = str(event['event_time'])[0:19]
                print(event['event_time'])
                print('event card id',event['cardid'])
                data2 = {'cardid': event['cardid']}
                data[0].update(data2)
                print('data ', data[0])
                #data[0]['cardId'] = event['cardid']
                api_log(request, 'api/lastevent', data, 'Post',
                        {'event': event, 'status_code': status.HTTP_200_OK, 'counter': globals.COUNTER})
                # test only cmh
                # obj = AuditDetails.objects.all().last()
                # ag_counter = model_to_dict(obj)
                # print("Audit details:", ag_counter)
                # test end cmh
                return Response(
                    {'event': event, 'status_code': status.HTTP_200_OK, 'message': 'Successful get last event'})
        except Exception as e:
            print('ERROR DEVICE LAST EVENT VIEW:')
            print(e)
            obj = None
            # logger.warning('ERROR DEVICE LAST EVENT VIEW')
            api_log(request, 'api/lastevent', data, 'Post',
                    {'event': obj, 'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'counter': globals.COUNTER})
            return Response(
                {'event': obj, 'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'message': 'Error get last event'})


## 4. Add new event to database
class AddEventView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        print('ADD EVENT VIEW')
        data = request.data
        try:
            types = data[0]['device_type']
            device_id = data[0]['device_zone']
            event_id = data[0]['eventCode']
            device_type = {'reader': 1, 'input': 2, 'output': 3, 'slave_reader': 4, 'card': 5}

            print('types', types)
            print('device_id', device_id)
            print('event_id', event_id)
            print('date time', data[0]['dateTime'])
            print('card id', data[0]['cardId'])

            utc = pytz.utc
            time_now_utc = datetime.utcnow().replace(tzinfo=utc)
            str_time = str(time_now_utc)
            # print('time now_utc', str_time)
            utc_str = str_time[-6:]
            date_time = data[0]['dateTime'] + utc_str
            print('time', date_time)

            # counter = latest event + 1
            latest_event = Event.objects.latest('id')
            latest_event_pk = latest_event.pk
            obj = model_to_dict(latest_event)
            # print('latest event', obj)
            new_event = Event.objects.create(id=latest_event_pk+1, cardid=data[0]['cardId'], eventid=event_id,
                                             event_time=date_time, detail=0, zone=device_id,
                                             deviceid=device_id, devicetype=device_type[types], counter=obj['counter'],
                                             fc=obj['fc'])
            event = model_to_dict(new_event)
            # print('event', event)
            api_log(request, 'api/addevent', data, 'Post',
                    {'event': event, 'status_code': status.HTTP_200_OK, 'counter': globals.COUNTER})

            return Response({'event': event, 'status_code': status.HTTP_200_OK, 'message': 'Successful create event'})
        except Exception as e:
            print('ERROR ADD EVENT:')
            print(e)
            obj = None
            api_log(request, 'api/addevent', data, 'Post',
                    {'event': obj, 'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'counter': globals.COUNTER})
            return Response(
                {'event': obj, 'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'message': 'Error create event'})


## 5. Get all data from reader setting
class DeviceReaderSetting(APIView):
    permission_classes = [SafelistPermission]

    def get(self, request, pk):
        print('READER SETTING VIEW')
        device_data = {}
        try:
            sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        except socket.error:
            print('Failed to create socket')
            return HttpResponse(status=204)
        device_zone_high_byte, device_zone_low_byte = split_device_zone(int(pk))
        send_byte = [0x80, 0x09, 0x78, 0x45, 0x52, device_zone_high_byte, device_zone_low_byte]
        send_byte = calc_checksum(send_byte)
        send_byte = bytearray(send_byte)

        try:
            sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
            recvdata = recv_timeout(sock_udp)
            sock_udp.close()
            command = chr(recvdata[3])
            subcommand = chr(recvdata[4])
            if command != 'E' or subcommand != 'R':
                return HttpResponse(status=204)

            name = DeviceReaders.objects.get(id=pk).name

            device_data = {'value1': name}  # name
            device_data.update({'value2': pk})  # id

            for i in range(3, 21):
                data = int.from_bytes(recvdata[(2 + i):(2 + i) + 1], 'big', signed=False)
                tmp_dict = {'value' + str(i): data}
                device_data.update(tmp_dict)
            tmp_dict = int.from_bytes(recvdata[23:25], 'big', signed=False)
            device_data.update({'value21': tmp_dict})

            maxPinRetry = 3
            maxAccessDeniedBefReaderLock = 3
            secondsReaderLock = 30
            maximumInvalidPinBefCardIsolate = 3
            maximumAccessDeniedBefCardIsolate = 3
            data_rd = getAccessLimit(int(pk) - 1)

            if data_rd != "":
                maxPinRetry = int(data_rd[0])
                maxAccessDeniedBefReaderLock = int(data_rd[1])
                secondsReaderLock = int.from_bytes(data_rd[2:4], byteorder='little')
                maximumInvalidPinBefCardIsolate = int(data_rd[4])
                maximumAccessDeniedBefCardIsolate = int(data_rd[5])

            device_data.update({'value22': maxPinRetry})
            device_data.update({'value23': maxAccessDeniedBefReaderLock})
            device_data.update({'value24': secondsReaderLock})
            device_data.update({'value25': maximumInvalidPinBefCardIsolate})
            device_data.update({'value26': maximumAccessDeniedBefCardIsolate})
            api_log(request, 'api/readersetting', {'pk': pk}, 'Get',
                    {'status_code': status.HTTP_200_OK, 'counter': globals.COUNTER})
            return Response({'result': device_data, 'status_code': status.HTTP_200_OK,
                             'message': 'Successfully get reader setting'})
        except Exception as e:
            print("ERROR DEVICE STATUS VIEW")
            print(e)
            api_log(request, 'api/readersetting', {'pk': pk}, 'Get',
                    {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'counter': globals.COUNTER})
            return Response(
                {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'message': 'Error get device status'})


## 6. Add card reader data to database
class AddCardReaderView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        print('ADD CARDREADER VIEW')
        data = request.data
        try:
            CardReader.objects.update_or_create(card_id=data[0]['card_id'], defaults={'reader_id': int(data[0]['reader_id']),
                                                                                  'reader_type': int(
                                                                                      data[0]['reader_type'])})

            api_log(request, 'api/addcardreader', data, 'Post',
                    {'status_code': status.HTTP_200_OK, 'counter': globals.COUNTER})
            return Response({'status_code': status.HTTP_200_OK, 'message': 'Successful create CardReader data'})
        except Exception as e:
            print('ERROR ADD CARDREADER:')
            print(e)
            api_log(request, 'api/addcardreader', data, 'Post',
                    {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'counter': globals.COUNTER})
            return Response(
                {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'message': 'Error create CardReader data'})


## 7. Check if card reader data exists in database
class CheckCardReaderView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        print('CHECK CARDREADER VIEW')
        data = request.data
        try:
            cardreader = CardReader.objects.filter(card_id=data['cardId'], reader_type=data['reader_type'],
                                                   reader_id=data['readerId'])
            data_exists = False
            if cardreader:
                data_exists = True
            api_log(request, 'api/checkcardreader', data, 'Post',
                    {'data_exists': data_exists, 'status_code': status.HTTP_200_OK, 'counter': globals.COUNTER})
            return Response({'status_code': status.HTTP_200_OK, 'data_exists': data_exists})
        except Exception as e:
            print('ERROR ADD CARDREADER:')
            print(e)
            api_log(request, 'api/checkcardreader', data, 'Post',
                    {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'counter': globals.COUNTER})
            return Response(
                {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'message': 'Error create CardReader data'})


## 8. Add transaction data to database
class AddTransactionView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        print('ADD TRANSACTION VIEW')
        data = request.data
        try:
            access_code = {'01': 1, '02': 2}
            new_card = Transaction.objects.create(card_id=data['card_id'], reader_id=int(data['reader_id']),
                                                  access_type=access_code[data['event_code']])
            api_log(request, 'api/addtransaction', data, 'Post',
                    {'status_code': status.HTTP_200_OK, 'counter': globals.COUNTER})
            return Response({'status_code': status.HTTP_200_OK, 'message': 'Successfully add transaction'})
        except Exception as e:
            print('ERROR ADD TRANSACTION:')
            print(e)
            api_log(request, 'api/addtransaction', data, 'Post',
                    {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'counter': globals.COUNTER})
            return Response({'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'message': 'Error add transaction'})


## 9. Check destinated reader for a card from database
class DestinatedReaderView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        print('DESTINATED READER VIEW')
        data = request.data
        try:
            new_card = DestinatedReader.objects.filter(card_id=data['card_id'])
            if new_card:
                destinated_reader = new_card.destinated_reader_id
            else:
                destinated_reader = ''
            api_log(request, 'api/destinatedreader', data, 'Post',
                    {'status_code': status.HTTP_200_OK, 'counter': globals.COUNTER})
            return Response({'status_code': status.HTTP_200_OK, 'message': 'Successfully check destinated reader',
                             'destinated_reader': destinated_reader})
        except Exception as e:
            print('ERROR DESTINATED READER:')
            print(e)
            api_log(request, 'api/destinatedreader', data, 'Post',
                    {'destinated_reader': '', 'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR,
                     'counter': globals.COUNTER})
            return Response(
                {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'message': 'Error check destinated reader',
                 'destinated_reader': ''})


## 10. Check transaction data from database based on card ID and reader ID
class CheckTransactionView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        print('CHECK TRANSACTION VIEW')
        data = request.data
        try:
            trans = Transaction.objects.filter(card_id=data['card_id'], reader_id=data['reader_id'])
            event_time = str(trans.event_time)[0:19]
            api_log(request, 'api/checktransaction', data, 'Post',
                    {'access_type': trans.access_type, 'dateTime': event_time, 'status_code': status.HTTP_200_OK,
                     'counter': globals.COUNTER})
            return Response({'status_code': status.HTTP_200_OK, 'message': 'Successfully check destinated reader',
                             'access_type': trans.access_type, 'dateTime': event_time})
        except Exception as e:
            print('ERROR DESTINATED READER:')
            print(e)
            api_log(request, 'api/checktransaction', data, 'Post',
                    {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'counter': globals.COUNTER})
            return Response(
                {'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR, 'message': 'Error check destinated reader'})

        #### END Web API region ####

# Execute Python Script in floor plan
def floorplan_script(request, pk):
    print('ENTER FLOORPLAN SCRIPT')
    try:
        print('START FLOORPLAN SCRIPT')
        import os
        import sys

        script = Script.objects.get(pk=pk)
        script_path = str(script.script_path)

        sys.path.append("/root/p900webserver/script/import/")

        new_module = __import__(script_path[:-3])
        event = {}
        # test the return value of script execution
        event_status = new_module.exec_script(event)
        print('END FLOORPLAN SCRIPT')
        script_log(request, script_path, '', event_status, 'Floorplan')
        return HttpResponse(status=204)
        # return HttpResponse(json.dumps(script_path), content_type = "application/json")
    except Exception as e:
        print('ERROR FLOORPLAN SCRIPT')
        print(e)
        script_log(request, script_path, '', {'void': e}, 'Floorplan')
        return HttpResponse(status=404)


# Execute pre/post Python Script
def exec_web_api(func, data, ip_addr):
    print('START CALL WEB API')
    data_folder = Path(globals.COUNTER_FILE_PATH)
    file_name = data_folder / "access_limit_counter.txt"
    print(file_name)
    print("Previous COUNTER:", globals.PREV_COUNTER)
    print("Global COUNTER:", globals.COUNTER)

    if globals.PREV_COUNTER != globals.COUNTER:
        globals.PREV_COUNTER = globals.COUNTER
        with open(file_name, 'w') as f:
            f.write(str(globals.COUNTER))

    try:
        if ip_addr == '':
            ip_addr = get_host()
            print('ip addr', ip_addr)
        else:
            try:
                # record = Safelist.objects.get(name=ip_addr)
                record = Safelist.objects.filter(name=ip_addr).first()
                if record:
                    record_details = model_to_dict(record)
                    print('record_details', record_details)
                    ip_addr = record_details['ip_addr']
                    print('ip addr', ip_addr)
                else:
                    record = Safelist.objects.filter(ip_addr=ip_addr).first()
                    if record:
                        record_details = model_to_dict(record)
                        print('record_details', record_details)
                        ip_addr = record_details['ip_addr']
                        print('ip addr', ip_addr)
                    else:
                        print('Error: No vaild IP address')
                        return {'status_code': 400}

            except Exception as e:
                print('Error: No vaild IP address')
                print(e)
                return {'status_code': 400}

        if data:
            print('data', data)
            print('ip addr', ip_addr)
            if func == "get_device_setting":
                device_type = {'reader': 1, 'input': 2, 'output': 3}
                api_setting = {'reader': 'readersetting'}
                url = 'http://' + ip_addr + ':8000/api/' + api_setting[data[0]['device_type']] + '/' + str(
                    data[0]['device_zone'])
                response = requests.get(url)
            elif func == "device_status":
                if data[0]['device_type'] != '': # and data[0]['device_zone'] != 0:
                    url = 'http://' + ip_addr + ':8000/api/' + WEB_API_DICTIONARY[func] + '/'
                response = requests.post(url, json=data)
            else:
                url = 'http://' + ip_addr + ':8000/api/' + WEB_API_DICTIONARY[func] + '/'
                print(url)
                response = requests.post(url, json=data)

            jsonRes = response.json()
            # print('jsonRes:', jsonRes)
            return (jsonRes)
        else:
            print('no data')
            return ({'status_code': 400})
    except Exception as e:
        print('CALL WEB API ERROR')
        print(e)
        return ({'status_code': 400})


def getAccessLimit(reader_id):
    if (reader_id < ACCESSLIMIT_MAX_SUM):
        return settings_read(ACCESSLIMIT_FILE_NAME, reader_id, ACCESSLIMIT_INFO_BYTES)
    else:
        return ""
