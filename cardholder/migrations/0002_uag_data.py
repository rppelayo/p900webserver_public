# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.core.management import call_command
from django.db import migrations

def add_uag(apps, schema_editor):
    Uags = apps.get_model('cardholder', 'Uag')
    Uags.objects.bulk_create(
        [Uags(id = '%d' %x, name = 'UAG%d' %x, description = 'UAG%d' %x) for x in range(1, 5)] + [Uags(id = '%d' %i) for i in range(5, 1025)])

def remove_uag(apps, schema_editor):
    Uags = apps.get_model('cardholder', 'Uag')
    Uags.objects.all().delete()

class Migration(migrations.Migration):

    dependencies = [
        ('cardholder', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(add_uag, reverse_code = remove_uag),
    ]