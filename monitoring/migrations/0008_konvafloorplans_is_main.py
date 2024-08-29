# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('monitoring', '0007_konvafloorplans'),
    ]

    operations = [
        migrations.AddField(
            model_name='konvafloorplans',
            name='is_main',
            field=models.BooleanField(default=False),
        ),
    ]
