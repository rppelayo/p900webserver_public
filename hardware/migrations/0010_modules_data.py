# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.core.management import call_command
from django.db import migrations, models


def add_module(apps, schema_editor):
    ModuleConfig = apps.get_model('hardware', 'ModuleConfig')
    ModuleConfig.objects.bulk_create([
        ModuleConfig(id = 1, address = 0x81),
        ModuleConfig(id = 2, address = 0x82),
        ModuleConfig(id = 3, address = 0x83),
        ModuleConfig(id = 4, address = 0x84),
        ModuleConfig(id = 5, address = 0x85),
        ModuleConfig(id = 6, address = 0x86),
        ModuleConfig(id = 7, address = 0x87),
    ])

def remove_module(apps, schema_editor):
    ModuleConfig = apps.get_model('hardware', 'ModuleConfig')
    ModuleConfig.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0009_auto_20170530_1218'),
    ]

    operations = [
        migrations.AlterField(
            model_name='moduleconfig',
            name='description',
            field=models.CharField(blank=True, max_length=40, verbose_name='Description'),
        ),
        migrations.AlterField(
            model_name='moduleconfig',
            name='module_id',
            field=models.CharField(blank=True, verbose_name='Module ID', default='', max_length=50),
            preserve_default=False,
        ),
        migrations.RunPython(add_module, reverse_code = remove_module),
    ]
    