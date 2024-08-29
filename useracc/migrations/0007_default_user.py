# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.contrib.auth.hashers import make_password
from django.db import migrations, models

def add_user(apps, schema_editor):
    user = apps.get_model('useracc', 'Users')
    user.objects.create(login_id = "manager", idletime_logout = 0, is_superuser = True, password = make_password("manager"))

def remove_user(apps, schema_editor):
    user = apps.get_model('useracc', 'Users')
    user.objects.get(login_id = "manager").delete()

class Migration(migrations.Migration):

    dependencies = [
        ('useracc', '0006_auto_20160620_1821'),
    ]

    operations = [
        migrations.RunPython(add_user, reverse_code = remove_user),
    ]
