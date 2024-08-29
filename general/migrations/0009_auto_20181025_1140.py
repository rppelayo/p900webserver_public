# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models

def add_edit_types(apps, schema_editor):
    EventType = apps.get_model('general', 'EventType')
    EventCategories = apps.get_model('general', 'EventCategories')
    EventType.objects.bulk_create([
        EventType(event_category_id = EventCategories(1), event_source = 'Reader', event_code = '9B', event_message = 'Access Grant Event Action', device_zone = 1, system_alarm = False),
        EventType(event_category_id = EventCategories(5), event_source = 'Reader', event_code = '9A', event_message = 'DFO Event Action Restored', device_zone = 1, system_alarm = False),
        EventType(event_category_id = EventCategories(5), event_source = 'Reader', event_code = '99', event_message = 'DOTL Event Action Restored', device_zone = 1, system_alarm = False),
    ])
    
    t = EventType.objects.get(event_source = 'Reader', event_code = '27')
    t.event_message = 'DOTL Restored'
    t.save()

class Migration(migrations.Migration):
    
    dependencies = [
        ('general', '0008_auto_20181024_1335'),
    ]

    operations = [
        migrations.RunPython(add_edit_types)
    ]
