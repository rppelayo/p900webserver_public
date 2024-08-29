# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cardholder', '0002_uag_data'),
    ]

    operations = [
        migrations.AlterField(
            model_name='cardholdercard',
            name='csn',
            field=models.CharField(blank=True, unique=True, max_length=32),
        ),
    ]
