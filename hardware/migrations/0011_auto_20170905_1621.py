# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0010_modules_data'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='liftcontrolleroutputs',
            name='output_id',
        ),
        migrations.AddField(
            model_name='liftcontrolleroutputs',
            name='output_id',
            field=models.ForeignKey(default=0, verbose_name='Devices', to='hardware.DeviceOutputs'),
        ),
        migrations.RemoveField(
            model_name='liftcontrolleroutputs',
            name='reader_id',
        ),
        migrations.AddField(
            model_name='liftcontrolleroutputs',
            name='reader_id',
            field=models.ForeignKey(default=0, verbose_name='Reader No', to='hardware.DeviceReaders'),
        ),
    ]
