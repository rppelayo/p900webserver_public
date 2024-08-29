# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0020_devicereadersaction'),
    ]

    operations = [
        migrations.CreateModel(
            name='DeviceInputsAction',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('alarm_action', models.SmallIntegerField(blank=True, null=True, verbose_name='Alarm Activated Action', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('restore_action', models.SmallIntegerField(blank=True, null=True, verbose_name='Restore Action', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('fault_action', models.SmallIntegerField(blank=True, null=True, verbose_name='Fault ACtion', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('alarm_script', models.IntegerField(null=True, verbose_name='Alarm Activated Script', blank=True)),
                ('restore_script', models.IntegerField(null=True, verbose_name='Restore Script', blank=True)),
                ('fault_script', models.IntegerField(null=True, verbose_name='Fault Script', blank=True)),
                ('input_id', models.ForeignKey(default=0, verbose_name='Input No', to='hardware.DeviceInputs')),
            ],
        ),
    ]
