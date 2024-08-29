# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0008_auto_20170427_1452'),
    ]

    operations = [
        migrations.AlterField(
            model_name='controllergroups',
            name='group_id',
            field=models.SmallIntegerField(verbose_name='Group ID', validators=[django.core.validators.MinValueValidator(1)]),
        ),
        migrations.AlterField(
            model_name='eventaction',
            name='event_action_id',
            field=models.SmallIntegerField(verbose_name='Event Action ID', validators=[django.core.validators.MinValueValidator(1)]),
        ),
    ]
