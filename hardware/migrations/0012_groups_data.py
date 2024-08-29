# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.core.management import call_command
from django.db import migrations

def add_groups(apps, schema_editor):
    ControllerGroups = apps.get_model('hardware', 'ControllerGroups')
    ControllerGroups.objects.bulk_create([
        ControllerGroups(group_id = 51, name = 'Acknowledge Group', description = 'Acknowledge Group'),
        ControllerGroups(group_id = 52, name = 'Reset Group', description = 'Reset Group'),
        ControllerGroups(group_id = 53, name = 'Fire Group', description = 'Fire Group'),
        ControllerGroups(group_id = 54, name = 'Tamper Group', description = 'Tamper Group'),
    ])

def remove_groups(apps, schema_editor):
    ControllerGroups = apps.get_model('hardware', 'ControllerGroups')
    ControllerGroups.objects.all().delete()

class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0011_auto_20170905_1621'),
    ]

    operations = [
        migrations.RunPython(add_groups, reverse_code = remove_groups),
    ]
