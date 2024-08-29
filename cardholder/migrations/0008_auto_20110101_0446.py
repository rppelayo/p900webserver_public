# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cardholder', '0007_cardholdercard_mlg'),
    ]

    operations = [
        migrations.AlterField(
            model_name='cardholder',
            name='card_id',
            field=models.IntegerField(null=True, verbose_name='Card ID', blank=True),
        ),
        migrations.AlterField(
            model_name='cardholder',
            name='cardholder_no',
            field=models.CharField(max_length=50, blank=True),
        ),
    ]
