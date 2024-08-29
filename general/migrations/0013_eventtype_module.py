# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.db import migrations, models

def add_module_events(apps, schema_editor):
    EventType = apps.get_model('general', 'EventType')
    EventCategories = apps.get_model('general', 'EventCategories')
    
    new_events = []

    for i in range(1, 16):
        new_events.extend([
            EventType(event_category_id=EventCategories(1), event_source='Module', event_code='21', event_message=f'Module {i} Online', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(1), event_source='Module', event_code='22', event_message=f'Module {i} Offline', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(2), event_source='Module', event_code='23', event_message=f'Module {i} AC Fail Activated', device_zone=i, system_alarm=True),
            EventType(event_category_id=EventCategories(1), event_source='Module', event_code='24', event_message=f'Module {i} AC Fail Restored', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(2), event_source='Module', event_code='25', event_message=f'Module {i} Battery Low', device_zone=i, system_alarm=True),
            EventType(event_category_id=EventCategories(1), event_source='Module', event_code='26', event_message=f'Module {i} Battery Normal', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(1), event_source='Module', event_code='27', event_message=f'Module {i} NormalPower+BatteryChargeMode', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(1), event_source='Module', event_code='28', event_message=f'Module {i} LowPower+NoBatteryChargeMode', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(2), event_source='Module', event_code='31', event_message=f'Module {i} Fire Activated', device_zone=i, system_alarm=True),
            EventType(event_category_id=EventCategories(1), event_source='Module', event_code='32', event_message=f'Module {i} Fire Restored', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(2), event_source='Module', event_code='33', event_message=f'Module {i} Tamper Activated', device_zone=i, system_alarm=True),
            EventType(event_category_id=EventCategories(1), event_source='Module', event_code='34', event_message=f'Module {i} Tamper Restored', device_zone=i, system_alarm=False),
            EventType(event_category_id=EventCategories(2), event_source='Module', event_code='35', event_message=f'Module {i} Battery Fail', device_zone=i, system_alarm=True),
            EventType(event_category_id=EventCategories(2), event_source='Module', event_code='36', event_message=f'Module {i} Battery Off', device_zone=i, system_alarm=True),
        ])

    EventType.objects.bulk_create(new_events)

def remove_module_events(apps, schema_editor):
    EventType = apps.get_model('general', 'EventType')
    
    for i in range(1, 16):
        EventType.objects.filter(event_source='Module', event_message__startswith=f'Module {i}').delete()

class Migration(migrations.Migration):

    dependencies = [
        ('general', '0012_eventtype_input'),
    ]

    operations = [
        migrations.RunPython(add_module_events, reverse_code=remove_module_events),
    ]
