# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.db import migrations, models

def remove_input_events(apps, schema_editor):
    EventType = apps.get_model('general', 'EventType')
    EventType.objects.filter(event_source='Input').delete()

def add_new_input_events(apps, schema_editor):
    EventType = apps.get_model('general', 'EventType')
    EventCategories = apps.get_model('general', 'EventCategories')
    
    new_events = []

    for i in range(1, 449):
        new_events.extend([
            EventType(event_category_id=EventCategories(2), event_source='Input', event_code='11', event_message=f'Input {i} Activated', device_zone=i, system_alarm=True),
            EventType(event_category_id=EventCategories(1), event_source='Input', event_code='21', event_message=f'Input {i} Restored', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(3), event_source='Input', event_code='49', event_message=f'Input {i} OC Activated', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(1), event_source='Input', event_code='79', event_message=f'Input {i} OC Restored', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(3), event_source='Input', event_code='51', event_message=f'Input {i} SC Activated', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(1), event_source='Input', event_code='81', event_message=f'Input {i} SC Restored', device_zone=i, system_alarm=False),
        ])

    EventType.objects.bulk_create(new_events)

class Migration(migrations.Migration):

    dependencies = [
        ('general', '0011_auto_20181123_1143'),
    ]

    operations = [
        migrations.RunPython(remove_input_events, reverse_code=migrations.RunPython.noop),
        migrations.RunPython(add_new_input_events, reverse_code=migrations.RunPython.noop),
    ]
