# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models

def edit_types(apps, schema_editor):    
    EventType = apps.get_model('general', 'EventType')
    t = EventType.objects.get(event_source = 'Reader', event_code = '1D')
    t.event_message = 'Exit Button OC Activated'
    t.save()

class Migration(migrations.Migration):

    dependencies = [
        ('general', '0009_auto_20181025_1140'),
    ]

    operations = [
        migrations.RunPython(edit_types)
    ]
