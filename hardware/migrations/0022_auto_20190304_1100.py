# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import django.core.files.storage


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0021_deviceinputsaction'),
    ]

    operations = [
        migrations.AlterField(
            model_name='firmware',
            name='path',
            field=models.FileField(storage=django.core.files.storage.FileSystemStorage(location='/root/upload'), upload_to=''),
        ),
    ]
