from django import template


register = template.Library()


# @register.simple_tag
# def int_to_hex(value):
#    a = []
#    for i in range(len(value)):
#        hex = format(value[i], 'x')
#        if len(hex) < 2:
#            hex = '0' + hex
#        else:
#            hex = hex
#        a.append(hex)
#    b = ''.join(a).upper()
#    if len(b) < 16:
#        return '0'*(16-len(b)) + b
#    else:
#        return b


@register.simple_tag
def int_to_hex(value):
    if value:
        a = ""
        for i in value:
            hex = format(i, "x")
            b = "0" + hex if len(hex) < 2 else hex
            a += b
        return a.upper()
    else:
        return ""


@register.simple_tag
def online_status(value):
    if value == 1:
        return "green"
    else:
        return "red"
