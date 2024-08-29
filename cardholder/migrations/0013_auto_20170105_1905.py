# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0018_liftcontrolleroutputs_reader_no'),
        ('cardholder', '0012_auto_20180717_1138'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='mlgsettings',
            name='lift_output_id',
        ),
        migrations.AddField(
            model_name='mlgsettings',
            name='output_id',
            field=models.ForeignKey(default=0, verbose_name='Devices', to='hardware.DeviceOutputs'),
        ),
        migrations.AddField(
            model_name='mlgsettings',
            name='reader_id',
            field=models.ForeignKey(default=0, verbose_name='Reader No', to='hardware.DeviceReaders'),
        ),
    ]
