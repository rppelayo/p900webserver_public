# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models

def update_eventmessage(apps, schema_editor):
    
    # update event_message for event_code 59 
     
    EventType = apps.get_model('general', 'EventType')
    t = EventType.objects.get(id = 23)
    t.event_message = 'Multi Card Access Granted'
    t.save()
    
    tt = EventType.objects.get(id = 16)
    tt.event_message = 'Remote Control Card'
    tt.save()
    

class Migration(migrations.Migration):

    dependencies = [
        ('general', '0005_auto_20180808_1632'),
    ]

    operations = [
        migrations.RunPython(update_eventmessage),
    ]
