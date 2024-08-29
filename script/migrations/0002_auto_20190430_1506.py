# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import django.core.files.storage


class Migration(migrations.Migration):

    dependencies = [
        ('script', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='script',
            name='script_path',
            field=models.FileField(storage=django.core.files.storage.FileSystemStorage(location='/root/p900webserver/script/import'), upload_to=''),
        ),
    ]
