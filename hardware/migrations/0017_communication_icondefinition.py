# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0016_eventaction_script_id'),
    ]

    operations = [
        migrations.CreateModel(
            name='Communication',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True)),
                ('host_name', models.CharField(max_length=50, blank=True)),
                ('ip_address', models.CharField(max_length=20, blank=True)),
                ('gateway', models.CharField(max_length=20, blank=True)),
                ('netmask', models.CharField(max_length=20, blank=True)),
                ('mac_address', models.CharField(max_length=20, blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='IconDefinition',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True)),
                ('name', models.CharField(max_length=50, blank=True)),
                ('description', models.CharField(max_length=100, blank=True)),
                ('type', models.SmallIntegerField()),
            ],
        ),
    ]
