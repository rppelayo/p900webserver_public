# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cardholder', '0006_auto_20110101_0025'),
    ]

    operations = [
        migrations.AddField(
            model_name='cardholdercard',
            name='mlg',
            field=models.ForeignKey(blank=True, to='cardholder.Mlg', null=True),
        ),
    ]
