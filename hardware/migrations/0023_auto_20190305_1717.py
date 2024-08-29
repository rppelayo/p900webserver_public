# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models

def edit_systemmode(apps, schema_editor):    
    SystemMode = apps.get_model('hardware', 'SystemMode')
    t = SystemMode.objects.get(pk = 6)
    t.name = 'Web Server Version'
    t.save()
    
class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0022_auto_20190304_1100'),
    ]

    operations = [
        migrations.RunPython(edit_systemmode)
    ]
