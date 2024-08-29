# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('script', '0001_initial'),
        ('hardware', '0015_auto_20180717_1753'),
    ]

    operations = [
        migrations.AddField(
            model_name='eventaction',
            name='script_id',
            field=models.ForeignKey(verbose_name='Script ID', blank=True, to='script.Script', null=True),
        ),
    ]
