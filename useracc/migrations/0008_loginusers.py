# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('useracc', '0007_default_user'),
    ]

    operations = [
        migrations.CreateModel(
            name='LoginUsers',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('ip_address', models.GenericIPAddressField(verbose_name='IP Address')),
                ('login_id', models.CharField(max_length=30, verbose_name='Login ID')),
                ('session', models.CharField(max_length=40, verbose_name='Session Key')),
            ],
        ),
    ]
