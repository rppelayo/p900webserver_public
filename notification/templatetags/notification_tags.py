from django import template
from hardware.models import DeviceInputs, DeviceOutputs, DeviceReaders
from setting.models import AccessSchedules
from django.http import HttpResponse

register = template.Library()

@register.filter()
def noti_schedule(value):
    return AccessSchedules.objects.get(id = value)

@register.simple_tag
def device_details(source, device_id, device_col):
    try:
        if source == 1:
            return "P900"
        elif source == 2:
            return getattr(DeviceInputs.objects.get(id = device_id), device_col)
        elif source == 3:
            return getattr(DeviceOutputs.objects.get(id = device_id), device_col)
        else:
            return getattr(DeviceReaders.objects.get(id = device_id), device_col)
    except:
        return "Wrong column name!"