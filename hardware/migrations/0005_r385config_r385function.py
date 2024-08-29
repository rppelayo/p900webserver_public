# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0004_auto_20110101_0025'),
    ]

    operations = [
        migrations.CreateModel(
            name='R385config',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True)),
                ('device_zone', models.SmallIntegerField(null=True, verbose_name='Zone', blank=True)),
                ('device_mode', models.SmallIntegerField(null=True, verbose_name='Mode', blank=True)),
                ('device_keypad', models.SmallIntegerField(null=True, verbose_name='Keypad', blank=True)),
                ('device_message', models.CharField(max_length=256, verbose_name='Message', blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='R385Function',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True)),
                ('device_zone', models.SmallIntegerField(null=True, verbose_name='Zone', blank=True)),
                ('fn_number', models.SmallIntegerField(null=True, verbose_name='Number', blank=True)),
                ('fn_data', models.CharField(max_length=20, null=True, verbose_name='Data', blank=True)),
                ('fn_color', models.CharField(max_length=10, null=True, verbose_name='Color', blank=True)),
            ],
        ),
    ]
