# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cardholder', '0003_auto_20161128_1728'),
    ]

    operations = [
        migrations.AddField(
            model_name='cardholder',
            name='cardholder_no',
            field=models.CharField(max_length=50, blank=True),
        ),
    ]
