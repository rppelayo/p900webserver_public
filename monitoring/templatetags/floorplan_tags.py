from django import template
import json

register = template.Library()


@register.filter()
def double_quote(value):
    return json.dumps(value)


@register.simple_tag
def mode_tag(type, mode):
    if type == "Reader":
        device_mode = {1: "Card", 2: "Pin only", 4: "Card & Pin"}
    elif type == "Input":
        device_mode = {1: "ARM", 0: "DISARM"}
    else:
        device_mode = {
            0: "Disable",
            1: "Latch",
            2: "Toggle",
            3: "Pulse",
            4: "Cycle",
            5: "Schedule",
            6: "Door Lock",
        }
    try:
        return device_mode[mode]
    except:
        return None


@register.simple_tag
def status_tag(type, status):
    if type == "Reader":
        device_status = {8: "Arm", 16: "Disarm", 32: "Unlock", 64: "Lock"}
    elif type == "Input":
        device_status = {2: "Activated", 1: "Deactivated", 3: "Open", 4: "Short"}
    else:
        device_status = {0: "Deactivated", 1: "Activated"}
    try:
        return device_status[status]
    except:
        return None
