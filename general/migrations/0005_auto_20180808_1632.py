# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models

def update_eventtype(apps, schema_editor):
    
    # update category_id for restored event to value 5
     
    EventType = apps.get_model('general', 'EventType')
    EventCategories = apps.get_model('general', 'EventCategories')
    
    for e in EventType.objects.filter(event_message__contains = 'Restored'):
        e.event_category_id = EventCategories(5)
        e.save()

class Migration(migrations.Migration):

    dependencies = [
        ('general', '0004_event_categories_starting_id'),
    ]

    operations = [
        migrations.RunPython(update_eventtype),
    ]
