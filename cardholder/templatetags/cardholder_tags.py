from django import template
from django.http import HttpResponse
from cardholder.models import Uag

register = template.Library()


@register.filter()
def fc_bit(value, fc):
    b_value = "{0:09b}".format(value)
    fc_list = [
        "is_handicap",
        "is_carpark",
        "is_visitor",
        "is_isolate",
        "is_management",
        "is_vip",
        "is_engineering",
        "is_guardtour",
        "is_access",
    ]
    if fc in fc_list:
        fc_index = fc_list.index(fc)
        fc_value = int(b_value[fc_index])
    if bool(fc_value) == True:
        return "YES"
    else:
        return "NO"


@register.filter()
def uags(value):
    if value == 0 or value == None:
        return ""
    else:
        return Uag.objects.get(id=value).name


@register.simple_tag
def card_date(d, m, y, h, t):
    # DD/MM/YYYY HH:MM
    dt = []
    # print(y)
    # if y != 0 or y != None:
    if y:
        for i in [d, m, h, t]:
            if len(str(i)) < 2:
                dt.append("0" + str(i))
            else:
                dt.append(str(i))
        dt.insert(2, str(y))
        # return (' '.join(['-'.join(dt[:3])] + [':'.join(dt[3:])]) + ':00').upper()
        return (" ".join(["-".join(dt[:3])] + [":".join(dt[3:])])).upper()
    else:
        return ""
