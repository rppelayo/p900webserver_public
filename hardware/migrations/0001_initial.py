# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='CardFormat',
            fields=[
                ('card_format_id', models.IntegerField(serialize=False, primary_key=True)),
                ('description', models.CharField(max_length=40)),
                ('card_format_type', models.IntegerField(null=True, blank=True)),
                ('id_data_length', models.SmallIntegerField(null=True, blank=True)),
                ('start_parity', models.SmallIntegerField(null=True, blank=True)),
                ('end_parity', models.SmallIntegerField(null=True, blank=True)),
                ('site_code_start', models.SmallIntegerField(null=True, blank=True)),
                ('site_code_length', models.SmallIntegerField(null=True, blank=True)),
                ('card_id_start', models.SmallIntegerField(null=True, blank=True)),
                ('card_id_length', models.SmallIntegerField(null=True, blank=True)),
                ('is_selected', models.NullBooleanField()),
            ],
        ),
        migrations.CreateModel(
            name='ControllerGroups',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('group_id', models.SmallIntegerField(verbose_name='Group ID')),
                ('name', models.CharField(max_length=30, verbose_name='Description')),
                ('description', models.CharField(max_length=100, blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='DeviceInputs',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True)),
                ('name', models.CharField(max_length=50, verbose_name='Name')),
                ('device_zone', models.SmallIntegerField(null=True, blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='DeviceOutputs',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True)),
                ('name', models.CharField(max_length=50, verbose_name='Name')),
                ('device_zone', models.SmallIntegerField(null=True, blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='DeviceReaders',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True)),
                ('name', models.CharField(max_length=50, verbose_name='Reader Name')),
                ('device_zone', models.SmallIntegerField(null=True, verbose_name='Zone', blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='EventAction',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('name', models.CharField(max_length=50, verbose_name='Name', blank=True)),
                ('event_action_id', models.SmallIntegerField(verbose_name='Event Action ID')),
                ('reader_command', models.IntegerField(blank=True, null=True, verbose_name='Reader Command', choices=[(1, 'Arm'), (2, 'Unlock'), (3, 'Lock'), (4, 'Grant Access'), (5, 'Isolate'), (6, 'Normal'), (7, 'Disarm')])),
                ('input_command', models.IntegerField(blank=True, null=True, verbose_name='Input Command', choices=[(1, 'Arm'), (2, 'Disarm'), (3, 'Isolate'), (4, 'Normal')])),
                ('output_command', models.IntegerField(blank=True, null=True, verbose_name='Output Command', choices=[(1, 'Activate'), (2, 'Deactivate'), (3, 'Isolate'), (4, 'Normal')])),
                ('send_host_event', models.BooleanField(verbose_name='Send Host Event')),
                ('send_terminal_event', models.BooleanField(verbose_name='Send Terminal Event')),
                ('group_id', models.ForeignKey(verbose_name='Group ID', to='hardware.ControllerGroups')),
            ],
        ),
        migrations.CreateModel(
            name='LiftControllerOutputs',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('output_id', models.ManyToManyField(to='hardware.DeviceOutputs', verbose_name='Devices')),
                ('reader_id', models.ForeignKey(verbose_name='Reader No', to='hardware.DeviceReaders')),
            ],
        ),
        migrations.CreateModel(
            name='SystemMode',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True)),
                ('name', models.CharField(max_length=50, blank=True)),
                ('information', models.CharField(max_length=50, blank=True)),
            ],
        ),
        migrations.AddField(
            model_name='controllergroups',
            name='input_id',
            field=models.ManyToManyField(to='hardware.DeviceInputs', verbose_name='All Input Member', blank=True),
        ),
        migrations.AddField(
            model_name='controllergroups',
            name='output_id',
            field=models.ManyToManyField(to='hardware.DeviceOutputs', verbose_name='All Output Member', blank=True),
        ),
        migrations.AddField(
            model_name='controllergroups',
            name='reader_id',
            field=models.ManyToManyField(to='hardware.DeviceReaders', verbose_name='All Reader Member', blank=True),
        ),
    ]
