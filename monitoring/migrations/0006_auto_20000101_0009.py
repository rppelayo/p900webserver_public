# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('monitoring', '0005_alarm_data'),
    ]

    operations = [
        migrations.AlterField(
            model_name='event',
            name='fc',
            field=models.IntegerField(),
        ),
    ]
