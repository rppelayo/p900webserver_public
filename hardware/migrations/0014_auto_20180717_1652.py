# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0013_auto_20180717_1141'),
    ]

    operations = [
        migrations.AlterField(
            model_name='eventaction',
            name='event_action_id',
            field=models.SmallIntegerField(verbose_name='Event Action ID', validators=[django.core.validators.MaxValueValidator(54), django.core.validators.MinValueValidator(1)]),
        ),
    ]
