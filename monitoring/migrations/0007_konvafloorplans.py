# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import jsonfield.fields


class Migration(migrations.Migration):

    dependencies = [
        ('monitoring', '0006_auto_20000101_0009'),
    ]

    operations = [
        migrations.CreateModel(
            name='KonvaFloorPlans',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('name', models.CharField(unique=True, max_length=50)),
                ('img_path', models.FileField(null=True, upload_to='floorplans', blank=True)),
                ('coordinates', jsonfield.fields.JSONField(default={'className': 'Stage', 'attrs': {'width': 'auto', 'height': 'auto'}, 'children': [{'className': 'Layer', 'attrs': {'draggable': True}, 'children': [{'className': 'Image', 'attrs': {'y': 50, 'x': 50, 'id': 'floorplanImage'}}]}]})),
            ],
        ),
    ]
