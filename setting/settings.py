import os
from django.contrib.auth.models import Permission
from hardware.models import DeviceOutputs


def settings_write(file_name, item_id, item_size, item_data):
    if os.path.isfile(file_name) == False:
        print("settings_write(): " + file_name + " is not exist.")
        f = open(file_name, "wb")
        f.close()
        # return False
    if item_id > 255 or item_size > 1024 or item_size < len(item_data):
        print("settings_write(): parameter error.")
        return False
    with open(file_name, "rb+") as fd:
        fd.seek(item_size * item_id, 0)
        fd.write(item_data)
        return True
    return False


def settings_read(file_name, item_id, item_size):
    if os.path.isfile(file_name) == False:
        print("settings_read(): " + file_name + " is not exist.")
        f = open(file_name, "wb")
        f.close()
        # return ""
    if item_id > 255 or item_size > 1024:
        print("settings_read(): parameter error")
        return ""
    if os.path.getsize(file_name) <= item_size * item_id:
        return ""
    with open(file_name, "rb") as fd:
        fd.seek(item_size * item_id, 0)
        buff = fd.read(item_size)
        return buff
    return ""


def pin_write(file_name, item_size, item_data):
    if os.path.isfile("useracc/" + file_name) == False:
        print("pin_write(): " + file_name + " is not exist.")
        return False
    if item_size > 1024 or item_size < len(item_data):
        print("pin_write(): parameter error.")
        return False
    with open("useracc/" + file_name, "rb+") as fd:
        # fd.seek(item_size, 0)
        fd.seek(0)
        fd.truncate()
        print("writeee")
        fd.write(item_data)
        return True
    return False


def pin_read(file_name, item_size):
    if os.path.isfile("useracc/" + file_name) == False:
        print("pin_read(): " + file_name + " is not exist.")
        return ""
    if item_size > 1024:
        print("pin_read(): parameter error")
        return ""
    if os.path.getsize("useracc/" + file_name) > item_size:
        return ""
    with open("useracc/" + file_name, "rb") as fd:
        # fd.seek(item_size, 0)
        buff = fd.read(item_size)
        return buff
    return ""


def getPermissionData():
    add_list = Permission.objects.filter(name__contains="Can add").values_list(
        "id", flat=True
    )
    change_list = Permission.objects.filter(name__contains="Can change").values_list(
        "id", flat=True
    )
    delete_list = Permission.objects.filter(name__contains="Can delete").values_list(
        "id", flat=True
    )
    view_list = Permission.objects.filter(name__contains="Can view").values_list(
        "id", flat=True
    )

    context = {
        "add_list": add_list,
        "change_list": change_list,
        "delete_list": delete_list,
        "view_list": view_list,
    }
    return context


def getDeviceOutputsName():
    output_list = DeviceOutputs.objects.order_by("device_zone").values_list(
        "name", flat=True
    )
    context = {"output_list": output_list}
    return context
