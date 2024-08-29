# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import django.contrib.postgres.fields


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0003_cardformat_data'),
    ]

    operations = [
        migrations.CreateModel(
            name='ModuleConfig',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('address', models.IntegerField(null=True, verbose_name='Address', blank=True)),
                ('status', models.IntegerField(null=True, verbose_name='Online', blank=True)),
                ('module_id', django.contrib.postgres.fields.ArrayField(size=None, null=True, base_field=models.IntegerField(), blank=True)),
                ('group_no', models.IntegerField(null=True, verbose_name='Group No.', blank=True)),
                ('is_isolate', models.IntegerField(null=True, verbose_name='Isolate', blank=True)),
                ('description', models.CharField(unique=True, max_length=40, verbose_name='Description', blank=True)),
                ('bom_rev', models.CharField(max_length=15, verbose_name='BOM Revision', blank=True)),
                ('test_date', models.CharField(max_length=15, verbose_name='Board Testing Date', blank=True)),
                ('serial_no', models.CharField(max_length=15, verbose_name='Serial Number', blank=True)),
                ('model_no', models.CharField(max_length=15, verbose_name='Model Number', blank=True)),
            ],
        ),
        migrations.AlterField(
            model_name='cardformat',
            name='card_format_type',
            field=models.IntegerField(null=True, verbose_name='Card Format Type', blank=True),
        ),
        migrations.AlterField(
            model_name='cardformat',
            name='card_id_length',
            field=models.SmallIntegerField(null=True, verbose_name='Card Id Length', blank=True),
        ),
        migrations.AlterField(
            model_name='cardformat',
            name='card_id_start',
            field=models.SmallIntegerField(null=True, verbose_name='Card Id Start', blank=True),
        ),
        migrations.AlterField(
            model_name='cardformat',
            name='end_parity',
            field=models.SmallIntegerField(null=True, verbose_name='End Parity', blank=True),
        ),
        migrations.AlterField(
            model_name='cardformat',
            name='id_data_length',
            field=models.SmallIntegerField(null=True, verbose_name='Id Data Length', blank=True),
        ),
        migrations.AlterField(
            model_name='cardformat',
            name='site_code_length',
            field=models.SmallIntegerField(null=True, verbose_name='Site Code Length', blank=True),
        ),
        migrations.AlterField(
            model_name='cardformat',
            name='site_code_start',
            field=models.SmallIntegerField(null=True, verbose_name='Site Code Start', blank=True),
        ),
        migrations.AlterField(
            model_name='cardformat',
            name='start_parity',
            field=models.SmallIntegerField(null=True, verbose_name='Start Parity', blank=True),
        ),
        migrations.AlterField(
            model_name='liftcontrolleroutputs',
            name='output_id',
            field=models.ManyToManyField(to='hardware.DeviceOutputs', verbose_name='All Output Member', blank=True),
        ),
        migrations.RemoveField(
            model_name='liftcontrolleroutputs',
            name='reader_id',
        ),
        migrations.AddField(
            model_name='liftcontrolleroutputs',
            name='reader_id',
            field=models.ManyToManyField(to='hardware.DeviceReaders', verbose_name='All Reader Member', blank=True),
        ),
    ]
