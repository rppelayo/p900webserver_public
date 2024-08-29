# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.core.management import call_command
from django.db import migrations, models

def add_categories(apps, schema_editor):
    EventCategories = apps.get_model('general', 'EventCategories')
    EventCategories.objects.bulk_create([
        EventCategories(id = 0, name = 'unknown', back_color = '100', icon_color = '100', priority = 3, raise_alert = False, icon_name = '', popup = False, alert_sound = '', system_categories = True, redirect_floorplan = False),
        EventCategories(id = 1, name = 'Normal', back_color = '#008300', icon_color = '#ffffff', priority = 0, raise_alert = False, importance_level = 0, icon_name = 'fa-check', popup = False, popup_prop = '{"CloseButton":false,"AddBehavior":false,"Debug":false,"Type":"success","Position":"toast-top-right","ShowDuration":1000,"HideDuration":1000,"TimeOut":1000,"ExtTimeOut":1000}', alert_sound = 'Select..', system_categories = False, redirect_floorplan = False),
        EventCategories(id = 2, name = 'Alarm', back_color = '#dd2d2d', icon_color = '#ffffff', priority = 0, raise_alert = True, importance_level = 10, icon_name = 'fa-exclamation-circle', popup = False, popup_prop = '{"CloseButton":true,"AddBehavior":false,"Debug":false,"Type":"warning","Position":"toast-top-right","ShowDuration":1000,"HideDuration":1000,"TimeOut":3000,"ExtTimeOut":1000}', alert_sound = 'Beeb2.mp3', system_categories = False, redirect_floorplan = True),
        EventCategories(id = 3, name = 'Fault', back_color = '#0004de', icon_color = '#ffffff', priority = 0, raise_alert = False, importance_level = 0, icon_name = 'fa-exclamation', popup = True, popup_prop = '{"CloseButton":false,"AddBehavior":false,"Debug":false,"Type":"info","Position":"toast-top-right","ShowDuration":1000,"HideDuration":1000,"TimeOut":0,"ExtTimeOut":1000}', alert_sound = 'Select..', system_categories = False, redirect_floorplan = False),
        EventCategories(id = 4, name = 'GuardTour', back_color = '#110000', icon_color = '#110000', priority = 5, raise_alert = False, importance_level = 0, icon_name = '', popup = False, alert_sound = 'Select..', system_categories = True, redirect_floorplan = False),
        EventCategories(id = 5, name = 'Restoration', back_color = '#377a22', icon_color = '#ffffff', priority = 0, raise_alert = False, importance_level = 0, icon_name = 'fa-thumbs-up', popup = False, popup_prop = '{"CloseButton":false,"AddBehavior":false,"Debug":false,"Type":"success","Position":"toast-top-right","ShowDuration":1000,"HideDuration":1000,"TimeOut":1000,"ExtTimeOut":1000}', alert_sound = 'Select..', system_categories = True, redirect_floorplan = False),
        EventCategories(id = 6, name = 'Custom Acknowledge', back_color = '#ff0000', icon_color = '#ffffff', priority = 0, raise_alert = False, importance_level = 0, icon_name = 'fa-exclamation-triangle', popup = True, popup_prop = '{"CloseButton":true,"AddBehavior":false,"Debug":false,"Type":"warning","Position":"toast-top-full-width","ShowDuration":1000,"HideDuration":1000,"TimeOut":0,"ExtTimeOut":1000}', alert_sound = 'Select..', system_categories = False, redirect_floorplan = False),
        EventCategories(id = 7, name = 'Access Revoke', back_color = '#ff0000', icon_color = '#ffffff', priority = 0, raise_alert = False, importance_level = 0, icon_name = 'fa-exclamation-triangle', popup = True, popup_prop = '{"CloseButton":true,"AddBehavior":false,"Debug":false,"Type":"error","Position":"toast-top-right","ShowDuration":1000,"HideDuration":1000,"TimeOut":0,"ExtTimeOut":1000}', alert_sound = 'Select..', system_categories = False, redirect_floorplan = False),
    ])

def remove_categories(apps, schema_editor):
    EventCategories = apps.get_model('general', 'EventCategories')
    EventCategories.objects.all().delete()

class Migration(migrations.Migration):

    dependencies = [
        ('general', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(add_categories, reverse_code = remove_categories),
    ]