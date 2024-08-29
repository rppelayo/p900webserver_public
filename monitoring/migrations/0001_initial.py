# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Event',
            fields=[
                ('id', models.IntegerField(primary_key=True, serialize=False)),
                ('cardid', models.CharField(blank=True, max_length=32)),
                ('eventid', models.CharField(blank=True, max_length=3)),
                ('event_time', models.DateTimeField(default=django.utils.timezone.now)),
                ('detail', models.SmallIntegerField()),
                ('zone', models.SmallIntegerField()),
                ('deviceid', models.SmallIntegerField()),
                ('devicetype', models.SmallIntegerField()),
                ('counter', models.SmallIntegerField()),
                ('fc', models.SmallIntegerField()),
            ],
        ),
    ]
