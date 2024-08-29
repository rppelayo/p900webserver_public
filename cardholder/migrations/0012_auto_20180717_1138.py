# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('cardholder', '0011_auto_20170530_1131'),
    ]

    operations = [
        migrations.AddField(
            model_name='cardholdercard',
            name='exp_minute',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
        migrations.AddField(
            model_name='cardholdercard',
            name='start_minute',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
        migrations.AlterField(
            model_name='cardholdercard',
            name='mlg',
            field=models.ForeignKey(on_delete=django.db.models.deletion.SET_NULL, blank=True, to='cardholder.Mlg', null=True),
        ),
    ]
