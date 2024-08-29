# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0005_r385config_r385function'),
    ]

    operations = [
        migrations.CreateModel(
            name='R385Default',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True)),
                ('number', models.SmallIntegerField(null=True, verbose_name='Number', blank=True)),
                ('message', models.CharField(max_length=256, verbose_name='Message', blank=True)),
                ('data', models.CharField(max_length=20, null=True, verbose_name='Data', blank=True)),
                ('color', models.CharField(max_length=10, null=True, verbose_name='Color', blank=True)),
            ],
        ),
    ]
