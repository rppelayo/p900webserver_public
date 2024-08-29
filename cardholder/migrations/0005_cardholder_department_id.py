# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cardholder', '0004_cardholder_cardholder_no'),
    ]

    operations = [
        migrations.AddField(
            model_name='cardholder',
            name='department_id',
            field=models.ForeignKey(blank=True, null=True, verbose_name='Department', to='cardholder.Department'),
        ),
    ]
