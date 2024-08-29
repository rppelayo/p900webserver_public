# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.core.management import call_command
from django.db import migrations, models

def add_r385default(apps, schema_editor):
    R385Default = apps.get_model('hardware', 'R385Default')
    R385Default.objects.bulk_create([
        R385Default(id = 1, number = 0, message = "WebENTRA Reader Series **** 200 Characters User Configurable Message **** SEASONS GREETINGS **** Touchscreen Scrambled Keypad **** 16 User Configurable Function Keys **** 2 x SAM Support ****", 
                    data = "", color = ""), 
        R385Default(id = 2, number = 1, message = "", data = "Lights On", color = "#6ec393"), 
        R385Default(id = 3, number = 2, message = "", data = "Lights Off", color = "#92d050"), 
        R385Default(id = 4, number = 3, message = "", data = "Aircon On", color = "#1b75bb"),
        R385Default(id = 5, number = 4, message = "", data = "Aircon Off", color = "#27a9e1"),
        R385Default(id = 6, number = 5, message = "", data = "Clock In", color = "#6a61ab"),
        R385Default(id = 7, number = 6, message = "", data = "Clock In", color = "#5c80c0"),
        R385Default(id = 8, number = 7, message = "", data = "Function A", color = "#ee4647"),
        R385Default(id = 9, number = 8, message = "", data = "Function B", color = "#ec9850"),
        R385Default(id = 10, number = 9, message = "", data = "Lights On", color = "#6ec393"), 
        R385Default(id = 11, number = 10, message = "", data = "Lights Off", color = "#92d050"), 
        R385Default(id = 12, number = 11, message = "", data = "Aircon On", color = "#1b75bb"),
        R385Default(id = 13, number = 12, message = "", data = "Aircon Off", color = "#27a9e1"),
        R385Default(id = 14, number = 13, message = "", data = "Clock In", color = "#6a61ab"),
        R385Default(id = 15, number = 14, message = "", data = "Clock In", color = "#5c80c0"),
        R385Default(id = 16, number = 15, message = "", data = "Function C", color = "#ee4647"),
        R385Default(id = 17, number = 16, message = "", data = "Function D", color = "#ec9850"),
        
    ])

def remove_385default(apps, schema_editor):
    R385Default = apps.get_model('hardware', 'R385Default')
    R385Default.objects.all().delete()

class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0006_r385default'),
    ]

    operations = [
        migrations.RunPython(add_r385default, reverse_code = remove_385default),
    ]
