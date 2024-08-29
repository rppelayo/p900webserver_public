# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.core.management import call_command
from django.db import migrations, models
from django.utils import timezone


def add_alarm(apps, schema_editor):
    Alarm = apps.get_model('monitoring', 'Alarm')
    Alarm.objects.create(id = 0, event_time = timezone.now())

def remove_alarm(apps, schema_editor):
    Alarm = apps.get_model('monitoring', 'Alarm')
    Alarm.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('monitoring', '0004_auto_20170327_1031'),
    ]

    operations = [
        migrations.RunPython(add_alarm, reverse_code = remove_alarm),
    ]
