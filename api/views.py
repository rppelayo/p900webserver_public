from django.shortcuts import get_object_or_404, render, redirect, HttpResponse
from general.models import EventType
from django.contrib.auth.decorators import permission_required
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.http import JsonResponse
from useracc.models import LoginUsers
from useracc.views import (
    cleanup_expired_sessions,
    remove_existing_user_sessions,
    add_login_event,
    add_logout_event,
    get_client_ip,
)
from os import path
from django.conf import settings
from django.utils import timezone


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
from report.audit_log import (
    log_addition,
    log_change,
    log_deletion,
    controller_log,
    script_log,
    api_log,
)
from monitoring.models import Event, Alarm
from cardholder.models import CardholderCard, Cardholder, Department
from django.forms.models import model_to_dict
from django.core import serializers
from setting.settings import settings_write, settings_read
from datetime import datetime, timedelta


from report.models import AuditLog, AuditDetails


from pathlib import Path

import pytz
import globals
import requests
from requests.auth import HTTPBasicAuth

UDPHOST = "localhost"
UDPPORT = 50001
ACCESSLIMIT_FILE_NAME = "/root/p900backups/accessLimit.bin"
ACCESSLIMIT_MAX_SUM = 64
ACCESSLIMIT_INFO_BYTES = 8
WEB_API_DICTIONARY = {
    "device_status": "devicestatus",
    "device_online_control": "onlinecontrol",
    "device_last_event": "lastevent",
    "create_event": "addevent",
    "create_cardreader_data": "addcardreader",
    "check_cardreader_data": "checkcardreader",
    "add_transaction": "addtransaction",
    "check_destinated_reader": "destinatedreader",
    "check_transaction": "checktransaction",
    "get_device_setting": "readersetting",
}


class SafelistPermission(BasePermission):
    def has_permission(self, request, view):
        remote_addr = request.META["REMOTE_ADDR"]
        eth0addr = get_host()
        if eth0addr != "":
            if remote_addr == eth0addr:
                return True
        safelist = Safelist.objects.filter(ip_addr=remote_addr).exists()
        if safelist:
            return True
        return False


def get_host():
    eth0addr = ""
    try:
        with open("/etc/network/interfaces") as infile:
            for line in infile:
                if line.strip():
                    words = line.split()
                    if words[0] == "address":
                        eth0addr = words[1]
    except:
        pass
    return eth0addr


class DeviceStatusView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        board_input_config = DeviceInputs.objects.filter(is_active=True).order_by("id")
        board_output_config = DeviceOutputs.objects.filter(is_active=True).order_by(
            "id"
        )
        board_reader_config = DeviceReaders.objects.filter(is_active=True).order_by(
            "id"
        )
        inputs = []
        outputs = []
        readers = []
        dev_status = ""
        dev_isolate = ""
        data = request.data
        types = data[0]["device_type"]
        if types != "controller":
            pk = data[0]["device_zone"]

        try:
            sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        except socket.error:
            return HttpResponse(status=204)
        if types == "reader":
            send_byte = [0x80, 0x07, 0x78, 0x53, 0x52]
        elif types == "input":
            send_byte = [0x80, 0x07, 0x78, 0x53, 0x49]
        elif types == "output":
            send_byte = [0x80, 0x07, 0x78, 0x53, 0x4F]
        else:
            send_byte = [0x80, 0x07, 0x78, 0x53, 0x4F]

        send_byte = calc_checksum(send_byte)
        send_byte = bytearray(send_byte)

        try:
            sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
            recvdata = recv_timeout(sock_udp)

            if types != "controller":
                command = chr(recvdata[3])
                subcommand = chr(recvdata[4])

                if command != "S":
                    return HttpResponse(status=204)

                status_i = int.from_bytes(
                    recvdata[(4 + int(pk)) : (4 + int(pk)) + 1], "big", signed=False
                )

                if types == "reader":
                    status_desc = {8: "arm", 16: "disarm", 32: "unlock", 64: "lock"}
                    device_status = status_i & 0x78
                    dev_status = status_desc[device_status]
                elif types == "input":
                    if status_i & 0x40:
                        dev_status = "arm"
                    else:
                        dev_status = "disarm"

                    input_status = "error"
                    if status_i & 0x03 == 1:
                        input_status = "deactivated"
                    elif status_i & 0x03 == 2:
                        input_status = "activated"

                elif types == "output":
                    if status_i & 0x40:
                        dev_status = "activated"
                    else:
                        dev_status = "deactivated"

                if status_i & 0x80:
                    dev_isolate = "isolate"
                else:
                    dev_isolate = "normal"

                if types == "input":
                    result = {
                        "device_status": dev_status,
                        "input_status": input_status,
                        "device_isolate": dev_isolate,
                    }
                else:
                    result = {
                        "device_status": dev_status,
                        "device_isolate": dev_isolate,
                    }
            else:
                if data[0]["action"] == "rd_int":
                    global_var = 12345678
                else:
                    global_var = "abcdefg"

                dev_status = global_var
                dev_isolate = "NA"

                result = {"global_var": global_var}

            api_log(
                request,
                "api/devicestatus",
                data,
                "Post",
                {
                    "device_status": dev_status,
                    "device_isolate": dev_isolate,
                    "status_code": status.HTTP_200_OK,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {
                    "result": result,
                    "status_code": status.HTTP_200_OK,
                    "message": "Successfully get device status",
                }
            )
        except:
            api_log(
                request,
                "api/devicestatus",
                data,
                "Post",
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "message": "Error get device status",
                }
            )


class DeviceOnlineControlView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        data = request.data

        try:
            for x in data:
                online_ctrl = x["online_control"]
                device_type = x["device_type"]
                if device_type == "controller":
                    if online_ctrl == "write str":
                        message = x["message"]
                    elif online_ctrl == "write int":
                        message = x["message"]
                else:
                    device_zone = x["device_zone"]
                    device_zone_high_byte, device_zone_low_byte = split_device_zone(
                        device_zone
                    )

                send_byte = []

                if device_type == "reader":
                    if online_ctrl == "unlock":
                        dev_status = 0x31
                    elif online_ctrl == "lock":
                        dev_status = 0x32
                    elif online_ctrl == "arm":
                        dev_status = 0x33
                    elif online_ctrl == "access granted":
                        dev_status = 0x34
                    elif online_ctrl == "disarm":
                        dev_status = 0x35
                    else:
                        dev_status = 0
                    send_byte = [
                        0x80,
                        0x0A,
                        0x78,
                        0x41,
                        0x52,
                        device_zone_high_byte,
                        device_zone_low_byte,
                        dev_status,
                    ]
                elif device_type == "input":
                    if online_ctrl == "arm":
                        dev_status = 1
                    elif online_ctrl == "disarm":
                        dev_status = 2
                    else:
                        dev_status = 0
                    send_byte = [
                        0x80,
                        0x0A,
                        0x78,
                        0x41,
                        0x49,
                        device_zone_high_byte,
                        device_zone_low_byte,
                        dev_status,
                    ]
                elif device_type == "output":
                    if online_ctrl == "activated":
                        dev_status = 1
                    else:
                        dev_status = 0
                    send_byte = [
                        0x80,
                        0x0A,
                        0x78,
                        0x41,
                        0x4F,
                        device_zone_high_byte,
                        device_zone_low_byte,
                        dev_status,
                    ]

                send_byte = calc_checksum(send_byte)
                send_byte = bytearray(send_byte)
                sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
                sock_udp.close()

            api_log(
                request,
                "api/onlinecontrol",
                data,
                "Post",
                {"status_code": status.HTTP_200_OK, "counter": globals.COUNTER},
            )
            return Response(
                {
                    "status_code": status.HTTP_200_OK,
                    "message": "Successful online control",
                }
            )
        except Exception as e:
            api_log(
                request,
                "api/onlinecontrol",
                data,
                "Post",
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "message": "Error online control",
                }
            )


class DeviceLastEventView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        data = request.data
        try:
            prev_sec = data[0]["prev_sec"]
        except:
            prev_sec = 0

        try:
            types = data[0]["device_type"]
            device_id = data[0]["device_zone"]
            event_id = data[0]["event_id"]
            device_type = {
                "reader": 1,
                "input": 2,
                "output": 3,
                "slave_reader": 4,
                "card": 5,
            }

            utc = pytz.utc
            time_now_utc = datetime.utcnow().replace(tzinfo=utc)
            time_threshold = time_now_utc - timedelta(seconds=prev_sec)

            if prev_sec == 0:
                obj = Event.objects.filter(
                    devicetype=device_type[types], deviceid=device_id
                ).last()
            else:
                obj = Event.objects.filter(
                    devicetype=device_type[types],
                    deviceid=device_id,
                    event_time__gte=time_threshold,
                ).last()
            if not obj:
                event = {}
                api_log(
                    request,
                    "api/lastevent",
                    data,
                    "Post",
                    {
                        "event": event,
                        "status_code": status.HTTP_200_OK,
                        "counter": globals.COUNTER,
                    },
                )

                return Response(
                    {
                        "event": event,
                        "status_code": status.HTTP_200_OK,
                        "message": "No event",
                    }
                )
            else:
                event = model_to_dict(obj)
                event["event_time"] = str(event["event_time"])[0:19]
                data2 = {"cardid": event["cardid"]}
                data[0].update(data2)
                api_log(
                    request,
                    "api/lastevent",
                    data,
                    "Post",
                    {
                        "event": event,
                        "status_code": status.HTTP_200_OK,
                        "counter": globals.COUNTER,
                    },
                )
                return Response(
                    {
                        "event": event,
                        "status_code": status.HTTP_200_OK,
                        "message": "Successful get last event",
                    }
                )
        except Exception as e:
            obj = None
            api_log(
                request,
                "api/lastevent",
                data,
                "Post",
                {
                    "event": obj,
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {
                    "event": obj,
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "message": "Error get last event",
                }
            )


class AddEventView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        data = request.data
        try:
            types = data[0]["device_type"]
            device_id = data[0]["device_zone"]
            event_id = data[0]["eventCode"]
            device_type = {
                "reader": 1,
                "input": 2,
                "output": 3,
                "slave_reader": 4,
                "card": 5,
            }

            utc = pytz.utc
            time_now_utc = datetime.utcnow().replace(tzinfo=utc)
            str_time = str(time_now_utc)
            utc_str = str_time[-6:]
            date_time = data[0]["dateTime"] + utc_str

            latest_event = Event.objects.latest("id")
            latest_event_pk = latest_event.pk
            obj = model_to_dict(latest_event)
            new_event = Event.objects.create(
                id=latest_event_pk + 1,
                cardid=data[0]["cardId"],
                eventid=event_id,
                event_time=date_time,
                detail=0,
                zone=device_id,
                deviceid=device_id,
                devicetype=device_type[types],
                counter=obj["counter"],
                fc=obj["fc"],
            )
            event = model_to_dict(new_event)
            api_log(
                request,
                "api/addevent",
                data,
                "Post",
                {
                    "event": event,
                    "status_code": status.HTTP_200_OK,
                    "counter": globals.COUNTER,
                },
            )

            return Response(
                {
                    "event": event,
                    "status_code": status.HTTP_200_OK,
                    "message": "Successful create event",
                }
            )
        except Exception as e:
            obj = None
            api_log(
                request,
                "api/addevent",
                data,
                "Post",
                {
                    "event": obj,
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {
                    "event": obj,
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "message": "Error create event",
                }
            )


class DeviceReaderSetting(APIView):
    permission_classes = [SafelistPermission]

    def get(self, request, pk):
        device_data = {}
        try:
            sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        except socket.error:
            return HttpResponse(status=204)
        device_zone_high_byte, device_zone_low_byte = split_device_zone(int(pk))
        send_byte = [
            0x80,
            0x09,
            0x78,
            0x45,
            0x52,
            device_zone_high_byte,
            device_zone_low_byte,
        ]
        send_byte = calc_checksum(send_byte)
        send_byte = bytearray(send_byte)

        try:
            sock_udp.sendto(send_byte, (UDPHOST, UDPPORT))
            recvdata = recv_timeout(sock_udp)
            sock_udp.close()
            command = chr(recvdata[3])
            subcommand = chr(recvdata[4])
            if command != "E" or subcommand != "R":
                return HttpResponse(status=204)

            name = DeviceReaders.objects.get(id=pk).name

            device_data = {"value1": name}
            device_data.update({"value2": pk})

            for i in range(3, 21):
                data = int.from_bytes(
                    recvdata[(2 + i) : (2 + i) + 1], "big", signed=False
                )
                tmp_dict = {"value" + str(i): data}
                device_data.update(tmp_dict)
            tmp_dict = int.from_bytes(recvdata[23:25], "big", signed=False)
            device_data.update({"value21": tmp_dict})

            maxPinRetry = 3
            maxAccessDeniedBefReaderLock = 3
            secondsReaderLock = 30
            maximumInvalidPinBefCardIsolate = 3
            maximumAccessDeniedBefCardIsolate = 3
            data_rd = getAccessLimit(int(pk) - 1)

            if data_rd != "":
                maxPinRetry = int(data_rd[0])
                maxAccessDeniedBefReaderLock = int(data_rd[1])
                secondsReaderLock = int.from_bytes(data_rd[2:4], byteorder="little")
                maximumInvalidPinBefCardIsolate = int(data_rd[4])
                maximumAccessDeniedBefCardIsolate = int(data_rd[5])

            device_data.update({"value22": maxPinRetry})
            device_data.update({"value23": maxAccessDeniedBefReaderLock})
            device_data.update({"value24": secondsReaderLock})
            device_data.update({"value25": maximumInvalidPinBefCardIsolate})
            device_data.update({"value26": maximumAccessDeniedBefCardIsolate})
            api_log(
                request,
                "api/readersetting",
                {"pk": pk},
                "Get",
                {"status_code": status.HTTP_200_OK, "counter": globals.COUNTER},
            )
            return Response(
                {
                    "result": device_data,
                    "status_code": status.HTTP_200_OK,
                    "message": "Successfully get reader setting",
                }
            )
        except Exception as e:
            api_log(
                request,
                "api/readersetting",
                {"pk": pk},
                "Get",
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "message": "Error get device status",
                }
            )


class AddCardReaderView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        data = request.data
        try:
            CardReader.objects.update_or_create(
                card_id=data[0]["card_id"],
                defaults={
                    "reader_id": int(data[0]["reader_id"]),
                    "reader_type": int(data[0]["reader_type"]),
                },
            )

            api_log(
                request,
                "api/addcardreader",
                data,
                "Post",
                {"status_code": status.HTTP_200_OK, "counter": globals.COUNTER},
            )
            return Response(
                {
                    "status_code": status.HTTP_200_OK,
                    "message": "Successful create CardReader data",
                }
            )
        except Exception as e:
            api_log(
                request,
                "api/addcardreader",
                data,
                "Post",
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "message": "Error create CardReader data",
                }
            )


class CheckCardReaderView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        data = request.data
        try:
            cardreader = CardReader.objects.filter(
                card_id=data["cardId"],
                reader_type=data["reader_type"],
                reader_id=data["readerId"],
            )
            data_exists = False
            if cardreader:
                data_exists = True
            api_log(
                request,
                "api/checkcardreader",
                data,
                "Post",
                {
                    "data_exists": data_exists,
                    "status_code": status.HTTP_200_OK,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {"status_code": status.HTTP_200_OK, "data_exists": data_exists}
            )
        except Exception as e:
            api_log(
                request,
                "api/checkcardreader",
                data,
                "Post",
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "message": "Error create CardReader data",
                }
            )


class AddTransactionView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        data = request.data
        try:
            access_code = {"01": 1, "02": 2}
            new_card = Transaction.objects.create(
                card_id=data["card_id"],
                reader_id=int(data["reader_id"]),
                access_type=access_code[data["event_code"]],
            )
            api_log(
                request,
                "api/addtransaction",
                data,
                "Post",
                {"status_code": status.HTTP_200_OK, "counter": globals.COUNTER},
            )
            return Response(
                {
                    "status_code": status.HTTP_200_OK,
                    "message": "Successfully add transaction",
                }
            )
        except Exception as e:
            api_log(
                request,
                "api/addtransaction",
                data,
                "Post",
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "message": "Error add transaction",
                }
            )


class DestinatedReaderView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        data = request.data
        try:
            new_card = DestinatedReader.objects.filter(card_id=data["card_id"])
            if new_card:
                destinated_reader = new_card.destinated_reader_id
            else:
                destinated_reader = ""
            api_log(
                request,
                "api/destinatedreader",
                data,
                "Post",
                {"status_code": status.HTTP_200_OK, "counter": globals.COUNTER},
            )
            return Response(
                {
                    "status_code": status.HTTP_200_OK,
                    "message": "Successfully check destinated reader",
                    "destinated_reader": destinated_reader,
                }
            )
        except Exception as e:
            api_log(
                request,
                "api/destinatedreader",
                data,
                "Post",
                {
                    "destinated_reader": "",
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "message": "Error check destinated reader",
                    "destinated_reader": "",
                }
            )


class CheckTransactionView(APIView):
    permission_classes = [SafelistPermission]

    def post(self, request):
        data = request.data
        try:
            trans = Transaction.objects.filter(
                card_id=data["card_id"], reader_id=data["reader_id"]
            )
            event_time = str(trans.event_time)[0:19]
            api_log(
                request,
                "api/checktransaction",
                data,
                "Post",
                {
                    "access_type": trans.access_type,
                    "dateTime": event_time,
                    "status_code": status.HTTP_200_OK,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {
                    "status_code": status.HTTP_200_OK,
                    "message": "Successfully check destinated reader",
                    "access_type": trans.access_type,
                    "dateTime": event_time,
                }
            )
        except Exception as e:
            api_log(
                request,
                "api/checktransaction",
                data,
                "Post",
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "counter": globals.COUNTER,
                },
            )
            return Response(
                {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "message": "Error check destinated reader",
                }
            )


def floorplan_script(request, pk):
    try:
        import os
        import sys

        script = Script.objects.get(pk=pk)
        script_path = str(script.script_path)

        sys.path.append("/root/p900webserver/script/import/")

        new_module = __import__(script_path[:-3])
        event = {}
        event_status = new_module.exec_script(event)
        script_log(request, script_path, "", event_status, "Floorplan")
        return HttpResponse(status=204)
    except Exception as e:
        script_log(request, script_path, "", {"void": e}, "Floorplan")
        return HttpResponse(status=404)


def exec_web_api(func, data, ip_addr):
    data_folder = Path(globals.COUNTER_FILE_PATH)
    file_name = data_folder / "access_limit_counter.txt"

    if globals.PREV_COUNTER != globals.COUNTER:
        globals.PREV_COUNTER = globals.COUNTER
        with open(file_name, "w") as f:
            f.write(str(globals.COUNTER))

    try:
        if ip_addr == "":
            ip_addr = get_host()
        else:
            try:
                record = Safelist.objects.filter(name=ip_addr).first()
                if record:
                    record_details = model_to_dict(record)
                    ip_addr = record_details["ip_addr"]
                else:
                    record = Safelist.objects.filter(ip_addr=ip_addr).first()
                    if record:
                        record_details = model_to_dict(record)
                        ip_addr = record_details["ip_addr"]
                    else:
                        return {"status_code": 400}

            except Exception as e:
                return {"status_code": 400}

        if data:
            if func == "get_device_setting":
                device_type = {"reader": 1, "input": 2, "output": 3}
                api_setting = {"reader": "readersetting"}
                url = (
                    "http://"
                    + ip_addr
                    + ":8000/api/"
                    + api_setting[data[0]["device_type"]]
                    + "/"
                    + str(data[0]["device_zone"])
                )
                response = requests.get(url)
            elif func == "device_status":
                if data[0]["device_type"] != "":
                    url = (
                        "http://"
                        + ip_addr
                        + ":8000/api/"
                        + WEB_API_DICTIONARY[func]
                        + "/"
                    )
                response = requests.post(url, json=data)
            else:
                url = (
                    "http://" + ip_addr + ":8000/api/" + WEB_API_DICTIONARY[func] + "/"
                )
                response = requests.post(url, json=data)

            jsonRes = response.json()

            return jsonRes
        else:
            return {"status_code": 400}
    except Exception as e:
        return {"status_code": 400}


def getAccessLimit(reader_id):
    if reader_id < ACCESSLIMIT_MAX_SUM:
        return settings_read(ACCESSLIMIT_FILE_NAME, reader_id, ACCESSLIMIT_INFO_BYTES)
    else:
        return ""


@csrf_exempt
def api_login(request):
    ip = get_client_ip(request)
    if ip != "127.0.0.1":
        return JsonResponse(
            {"status": "failed", "message": "Access denied: Local requests only"},
            status=403,
        )

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(username=username, password=password)
        if user is not None:
            if user.last_login is None:
                return JsonResponse(
                    {
                        "status": "failed",
                        "message": "First time login, please use Webserver.",
                    }
                )

            if user.is_password_expired():
                return JsonResponse(
                    {
                        "status": "failed",
                        "message": "Password expired, please use Webserver.",
                    }
                )

            cleanup_expired_sessions()
            remove_existing_user_sessions(ip)
            login(request, user)
            add_login_event(request, user, ip)
            return JsonResponse(
                {
                    "status": "success",
                    "message": "Login successful",
                    "session_token": request.session.session_key,
                }
            )
        else:
            return JsonResponse({"status": "failed", "message": "Invalid credentials"})

    return JsonResponse(
        {"status": "failed", "message": "Only POST requests are allowed"}
    )


@csrf_exempt
def api_logout(request):
    if request.method == "POST":
        session_token = request.META.get("HTTP_SESSION_TOKEN")
        login_record = LoginUsers.objects.filter(session=session_token).first()
        if login_record:
            User = get_user_model()
            try:
                request.user = User.objects.get(login_id=login_record.login_id)
            except User.DoesNotExist:
                return JsonResponse(
                    {"status": "failed", "message": "User does not exist"}
                )
            add_logout_event(request)
            login_record.delete()
            logout(request)
            return JsonResponse({"status": "success", "message": "Logout successful"})
        else:
            return JsonResponse(
                {
                    "status": "failed",
                    "message": "Invalid session token or user not logged in",
                }
            )

    return JsonResponse(
        {"status": "failed", "message": "Only POST requests are allowed"}
    )


@csrf_exempt
def api_loginstatus(request):
    session_token = request.META.get("HTTP_SESSION_TOKEN")
    if LoginUsers.objects.filter(session=session_token).exists():
        return JsonResponse({"status": "success", "message": "User is logged in"})
    else:
        return JsonResponse({"status": "failed", "message": "User is not logged in"})
