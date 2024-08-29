# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.db import migrations, models


def add_new_events(apps, schema_editor):
    EventType = apps.get_model('general', 'EventType')
    EventCategories = apps.get_model('general', 'EventCategories')
    
    new_events = []

    for i in range(1, 16):
        new_events.extend([
            EventType(event_category_id=EventCategories(3), event_source='Module', event_code='41', event_message=f'Module {i} CAN1 Disconnected', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(3), event_source='Module', event_code='42', event_message=f'Module {i} CAN2 Disconnected', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(1), event_source='Module', event_code='43', event_message=f'Module {i} CAN1 Reconnected', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(1), event_source='Module', event_code='44', event_message=f'Module {i} CAN2 Reconnected', device_zone=i, system_alarm=False),
        ])
    new_events.extend([
        EventType(event_category_id=EventCategories(3), event_source='Controller', event_code='22', event_message='ETH1 Disconnected', device_zone=1, system_alarm=False),
        EventType(event_category_id=EventCategories(3), event_source='Controller', event_code='23', event_message='ETH2 Disconnected', device_zone=1, system_alarm=False),
        EventType(event_category_id=EventCategories(1), event_source='Controller', event_code='24', event_message='ETH1 Reconnected', device_zone=1, system_alarm=False),
        EventType(event_category_id=EventCategories(1), event_source='Controller', event_code='25', event_message='ETH2 Reconnected', device_zone=1, system_alarm=False),
    ])
    EventType.objects.bulk_create(new_events)


def remove_new_events(apps, schema_editor):
    EventType = apps.get_model('general', 'EventType')
    
    module_event_codes_to_delete = ['41', '42', '43', '44',]
    for i in range(1, 16):
        for code in module_event_codes_to_delete:
            EventType.objects.filter(event_source='Module', event_code=code, event_message__contains=f'Module {i}').delete()

    controller_event_codes_to_delete = ['22', '23', '24', '25',]
    for code in controller_event_codes_to_delete:
        EventType.objects.filter(event_source='Controller', event_code=code, event_message__contains='ETH').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('general', '0013_eventtype_module'),
    ]

    operations = [
        migrations.RunPython(add_new_events, reverse_code=remove_new_events),
    ]
