# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('useracc', '0008_loginusers'),
    ]

    operations = [
        migrations.AlterField(
            model_name='users',
            name='idletime_logout',
            field=models.IntegerField(default=5),
        ),
    ]
