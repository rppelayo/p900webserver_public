# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0017_communication_icondefinition'),
    ]

    operations = [
        migrations.AddField(
            model_name='liftcontrolleroutputs',
            name='reader_no',
            field=models.SmallIntegerField(default=0),
        ),
    ]
