# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models

def edit_types(apps, schema_editor):    
    EventType = apps.get_model('general', 'EventType')
    EventType.objects.filter(event_source = 'Card', event_code = '03').update(event_message='Anti-passback')
    EventType.objects.filter(event_source = 'Reader', event_code = '8A').update(event_message='Guard Tour (Event Action)')
    EventType.objects.filter(event_source = 'Reader', event_code = '8B').update(event_message='Engineering (Event Action)')
    EventType.objects.filter(event_source = 'Reader', event_code = '8C').update(event_message='VIP (Event Action)')
    EventType.objects.filter(event_source = 'Reader', event_code = '8D').update(event_message='Management (Event Action)')
    EventType.objects.filter(event_source = 'Reader', event_code = '8E').update(event_message='Access Granted (Event Action)')
    EventType.objects.filter(event_source = 'Reader', event_code = '90').update(event_message='Access Denied (Event Action)')
    EventType.objects.filter(event_source = 'Reader', event_code = '96').update(event_message='DOTL (Event Action)')
    EventType.objects.filter(event_source = 'Reader', event_code = '97').update(event_message='Door Force Open (Event Action)')
    EventType.objects.filter(event_source = 'Reader', event_code = '98').update(event_message='No Lock Output Configured')
    EventType.objects.filter(event_source = 'Reader', event_code = '43').update(event_message='Mutual Authentication Soft Mode')

class Migration(migrations.Migration):

    dependencies = [
        ('general', '0010_auto_20181115_1448'),
    ]

    operations = [
        migrations.RunPython(edit_types)
    ]
