# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):

    dependencies = [
        ('cardholder', '0010_cardholdercard_version'),
    ]

    operations = [
        migrations.AlterField(
            model_name='cardholder',
            name='cardholder_no',
            field=models.CharField(max_length=12, blank=True),
        ),
        migrations.AlterField(
            model_name='cardholdercard',
            name='apb_one',
            field=models.SmallIntegerField(default=0, null=True, blank=True),
        ),
        migrations.AlterField(
            model_name='cardholdercard',
            name='apb_two',
            field=models.SmallIntegerField(default=0, null=True, blank=True),
        ),
        migrations.AlterField(
            model_name='cardholdercard',
            name='version',
            field=models.SmallIntegerField(default=0, null=True, blank=True, validators=[django.core.validators.MinValueValidator(0), django.core.validators.MaxValueValidator(65535)]),
        ),
    ]
