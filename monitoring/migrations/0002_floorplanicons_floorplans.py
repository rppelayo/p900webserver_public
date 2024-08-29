# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import jsonfield.fields


class Migration(migrations.Migration):

    dependencies = [
        ('monitoring', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='FloorPlanIcons',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False, auto_created=True, verbose_name='ID')),
                ('name', models.CharField(max_length=50)),
                ('device_icons', models.FileField(upload_to='icons')),
            ],
        ),
        migrations.CreateModel(
            name='FloorPlans',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False, auto_created=True, verbose_name='ID')),
                ('name', models.CharField(unique=True, max_length=50)),
                ('img_path', models.FileField(upload_to='floorplans', null=True, blank=True)),
                ('coordinates', jsonfield.fields.JSONField(default={'linkDataArray': [], 'class': 'go.GraphLinksModel', 'nodeDataArray': []})),
            ],
        ),
    ]
