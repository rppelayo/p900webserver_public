from django import template
import json

register = template.Library()


@register.filter()
def key(d, key_name):
    return d[key_name]
