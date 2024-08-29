# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cardholder', '0009_auto_20110101_1948'),
    ]

    operations = [
        migrations.AddField(
            model_name='cardholdercard',
            name='version',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
    ]
