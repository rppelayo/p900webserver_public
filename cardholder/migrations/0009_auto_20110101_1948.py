# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cardholder', '0008_auto_20110101_0446'),
    ]

    operations = [
        migrations.AddField(
            model_name='cardholdercard',
            name='apb_one',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
        migrations.AddField(
            model_name='cardholdercard',
            name='apb_two',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
    ]
