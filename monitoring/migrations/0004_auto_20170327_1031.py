# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ('monitoring', '0003_alarm'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='alarm',
            name='acknowledge',
        ),
        migrations.RemoveField(
            model_name='alarm',
            name='device_status',
        ),
        migrations.AddField(
            model_name='alarm',
            name='deviceid',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
        migrations.AddField(
            model_name='alarm',
            name='devicetype',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
        migrations.AddField(
            model_name='alarm',
            name='event_code',
            field=models.CharField(max_length=12, blank=True),
        ),
        migrations.AddField(
            model_name='alarm',
            name='event_time',
            field=models.DateTimeField(default=django.utils.timezone.now),
        ),
        migrations.AddField(
            model_name='alarm',
            name='is_acknowledge',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='alarm',
            name='is_restore',
            field=models.BooleanField(default=False),
        ),
        migrations.AlterField(
            model_name='alarm',
            name='event_id',
            field=models.IntegerField(null=True, blank=True),
        ),
    ]
