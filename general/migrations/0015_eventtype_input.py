# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.db import migrations, models


def add_new_input_events(apps, schema_editor):
    EventType = apps.get_model('general', 'EventType')
    EventCategories = apps.get_model('general', 'EventCategories')
    
    new_events = []

    for i in range(1, 449):
        new_events.extend([
            EventType(event_category_id=EventCategories(3), event_source='Input', event_code='91', event_message=f'Input {i} Event Action Fault', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(3), event_source='Input', event_code='92', event_message=f'Input {i} Event Action Activated', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(1), event_source='Input', event_code='93', event_message=f'Input {i} Event Action Restored', device_zone=i, system_alarm=False),
        ])

    EventType.objects.bulk_create(new_events)


def remove_new_input_events(apps, schema_editor):
    EventType = apps.get_model('general', 'EventType')

    for i in range(1, 449):
        EventType.objects.filter(
            event_source='Input', 
            device_zone=i, 
            event_code__in=['91', '92', '93']
        ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('general', '0014_eventtype_controller'),
    ]

    operations = [
        migrations.RunPython(add_new_input_events, reverse_code=remove_new_input_events),
    ]
