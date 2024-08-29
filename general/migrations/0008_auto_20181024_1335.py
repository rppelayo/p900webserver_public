# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models

def add_types(apps, schema_editor):
    EventType = apps.get_model('general', 'EventType')
    EventCategories = apps.get_model('general', 'EventCategories')
    EventType.objects.bulk_create([
        EventType(event_category_id = EventCategories(1), event_source = 'Input', event_code = '91', event_message = 'Fault Input Event Action', device_zone = 1, system_alarm = False),
        EventType(event_category_id = EventCategories(1), event_source = 'Input', event_code = '92', event_message = 'Input Event Action Activated', device_zone = 1, system_alarm = False),
        EventType(event_category_id = EventCategories(5), event_source = 'Input', event_code = '93', event_message = 'Input Event Action Restored', device_zone = 1, system_alarm = False),
    ])

class Migration(migrations.Migration):

    dependencies = [
        ('general', '0007_securityaccess'),
    ]

    operations = [
        migrations.RunPython(add_types)
    ]
