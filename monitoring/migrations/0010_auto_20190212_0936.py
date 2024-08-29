# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import jsonfield.fields


class Migration(migrations.Migration):

    dependencies = [
        ('monitoring', '0009_auto_20190109_1503'),
    ]

    operations = [
        migrations.AlterField(
            model_name='konvafloorplans',
            name='coordinates',
            field=jsonfield.fields.JSONField(default={'className': 'Layer', 'attrs': {'draggable': True}, 'children': [{'className': 'Image', 'attrs': {'y': 0, 'x': 0, 'id': 'floorplanImage'}}]}),
        ),
    ]
