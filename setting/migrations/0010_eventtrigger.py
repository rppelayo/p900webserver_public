# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('setting', '0009_schedule_setting_starting_id'),
    ]

    operations = [
        migrations.CreateModel(
            name='EventTrigger',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True)),
                ('object', models.IntegerField(null=True, blank=True)),
                ('object_id', models.CharField(max_length=50)),
                ('event_type', models.IntegerField(null=True, blank=True)),
                ('action_sequence', models.IntegerField(null=True, blank=True)),
            ],
        ),
    ]
