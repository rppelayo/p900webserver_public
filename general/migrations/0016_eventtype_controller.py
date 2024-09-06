# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.db import migrations, models


def update_event_codes(apps, schema_editor):
    EventType = apps.get_model('general', 'EventType')

    EventType.objects.filter(event_source='Controller', event_code='22').update(event_code='2B')
    EventType.objects.filter(event_source='Controller', event_code='23').update(event_code='2C')
    EventType.objects.filter(event_source='Controller', event_code='24').update(event_code='2D')
    EventType.objects.filter(event_source='Controller', event_code='25').update(event_code='2E')


def revert_event_codes(apps, schema_editor):
    EventType = apps.get_model('general', 'EventType')

    EventType.objects.filter(event_source='Controller', event_code='2B').update(event_code='22')
    EventType.objects.filter(event_source='Controller', event_code='2C').update(event_code='23')
    EventType.objects.filter(event_source='Controller', event_code='2D').update(event_code='24')
    EventType.objects.filter(event_source='Controller', event_code='2E').update(event_code='25')


class Migration(migrations.Migration):

    dependencies = [
        ('general', '0015_eventtype_input'),
    ]

    operations = [
        migrations.RunPython(update_event_codes, reverse_code=revert_event_codes),
    ]
