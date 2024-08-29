# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import jsonfield.fields


class Migration(migrations.Migration):

    dependencies = [
        ('monitoring', '0008_konvafloorplans_is_main'),
    ]

    operations = [
        migrations.AlterField(
            model_name='konvafloorplans',
            name='coordinates',
            field=jsonfield.fields.JSONField(default={'className': 'Layer', 'attrs': {'draggable': True}, 'children': [{'className': 'Image', 'attrs': {'y': 50, 'x': 50, 'id': 'floorplanImage'}}]}),
        ),
    ]
