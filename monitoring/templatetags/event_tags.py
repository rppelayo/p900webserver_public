from django import template
from general.models import EventType, EventCategories
from hardware.models import DeviceInputs, DeviceOutputs, DeviceReaders
from cardholder.models import Cardholder, CardholderCard
from django.http import HttpResponse


register = template.Library()


@register.simple_tag
def int_to_hex(value):
    a = []
    for i in range(len(value)):
        hex = format(value[i], "x")
        if len(hex) < 2:
            hex = "0" + hex
        else:
            hex = hex
        a.append(hex)
    b = "".join(a).upper()
    if len(b) < 16:
        return "0" * (16 - len(b)) + b
    else:
        return b


@register.filter()
def cardholder_name(value):
    try:
        ch_name = Cardholder.objects.get(
            card_id=CardholderCard.objects.get(csn=value).id
        ).ch_name
        return ch_name
    except:
        return value


@register.simple_tag
def event_type(type, event_id, device_id):

    eventsource = None
    if type == 5:
        eventsource = "Card"
    elif type == 0:
        eventsource = "Controller"
    elif type == 1:
        eventsource = "Reader"
    elif type == 2:
        eventsource = "Input"
    elif type == 3:
        eventsource = "Output"
    elif type == 7:
        eventsource = "Audit"
    elif type == 8 or type == 11:
        eventsource = "Module"

    if eventsource is None:
        return "Not in Event List"

    try:
        result = EventType.objects.get(
            event_code=event_id, event_source=eventsource, device_zone=device_id
        )
        return result
    except EventType.DoesNotExist:
        return "Not in Event List"
    except Exception as e:
        return "Not in Event List"


@register.simple_tag
def event_message(type, event_id, device_id):
    try:
        if type == 3:
            if event_id == "96":
                return f"Output {device_id} activated"
            elif event_id == "97":
                return f"Output {device_id} deactivated"

        if type in [1, 5]:
            device_id = 1

        event = event_type(type, event_id, device_id)
        if event == "Not in Event List" or event is None:
            return "Not in Event List"

        message = getattr(event, "event_message", "Not in Event List")

        return message
    except Exception as e:
        return "Not in Event List"


@register.simple_tag
def event_backcolor(type, event_id, device_id):
    try:
        if type == 3:
            return EventCategories.objects.get(id=1).back_color

        if type in [1, 5]:
            device_id = 1

        event_category_id = event_type(type, event_id, device_id).event_category_id_id
        return EventCategories.objects.get(id=event_category_id).back_color
    except EventCategories.DoesNotExist:
        return EventCategories.objects.get(id=0).back_color
    except Exception as e:
        return EventCategories.objects.get(id=0).back_color


@register.simple_tag
def event_iconcolor(type, event_id, device_id):
    try:
        if type == 3:
            return EventCategories.objects.get(id=1).icon_color

        if type in [1, 5]:
            device_id = 1

        event_category_id = event_type(type, event_id, device_id).event_category_id_id
        return EventCategories.objects.get(id=event_category_id).icon_color
    except EventCategories.DoesNotExist:
        return EventCategories.objects.get(id=0).icon_color
    except Exception as e:
        return EventCategories.objects.get(id=0).icon_color


@register.simple_tag
def event_iconname(type, event_id, device_id):
    try:
        if type == 3:
            return EventCategories.objects.get(id=1).icon_name

        if type in [1, 5]:
            device_id = 1

        event_category_id = event_type(type, event_id, device_id).event_category_id_id
        return EventCategories.objects.get(id=event_category_id).icon_name
    except EventCategories.DoesNotExist:
        return EventCategories.objects.get(id=0).icon_name
    except Exception as e:
        return EventCategories.objects.get(id=0).icon_name


@register.simple_tag
def device_tag(deviceno, type):
    if type == 1 or type == 5:
        devicetype = DeviceReaders
    elif type == 2:
        devicetype = DeviceInputs
    elif type == 3:
        devicetype = DeviceOutputs
    elif type == 0:
        return "Controller"
    elif type == 7:
        return "Audit"
    elif type == 8 or type == 11:
        return f"Module {deviceno}"
    else:
        return "Device Type doesn't exist!"
    try:
        deviceobject = devicetype.objects.get(device_zone=deviceno)
        return deviceobject.name
    except:
        return "Device Type doesn't exist!"


@register.simple_tag
def event_dt(d, m, y, h, min, s):
    # DD/MM/YYYY HH:MM:SS
    dt = []
    for i in [d, m, h, min, s]:
        if len(str(i)) < 2:
            dt.append("0" + str(i))
        else:
            dt.append(str(i))
    if len(str(y)) < 4:
        yr = "20" + str(y)
    else:
        yr = str(y)
    dt.insert(2, yr)
    return " ".join(["/".join(dt[:3])] + [":".join(dt[3:])])


@register.filter()
def ack_event(value):
    return "'Reset'" if value == True else "'Acknowledge'"
