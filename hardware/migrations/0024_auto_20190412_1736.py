# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0023_auto_20190305_1717'),
    ]

    operations = [
        migrations.AddField(
            model_name='deviceinputs',
            name='is_active',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='deviceoutputs',
            name='is_active',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='devicereaders',
            name='is_active',
            field=models.BooleanField(default=False),
        ),
    ]
