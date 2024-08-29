# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.core.management import call_command
from django.db import migrations, models

def add_cardformat(apps, schema_editor):
    CardFormat = apps.get_model('hardware', 'CardFormat')
    CardFormat.objects.bulk_create([
        CardFormat(card_format_id = 1, description = 'STANDARD HID 26 BIT FORMAT', card_format_type = 2, id_data_length = 26, start_parity = 12, end_parity = 12, site_code_start = 2, site_code_length = 8, card_id_start = 10, card_id_length = 16, is_selected = False), 
        CardFormat(card_format_id = 2, description = 'STANDARD HID 37 BIT (H10302) FORMAT', card_format_type = 3, id_data_length = 37, start_parity = 18, end_parity = 18, site_code_start = 0, site_code_length = 0, card_id_start = 2, card_id_length = 35, is_selected = False), 
        CardFormat(card_format_id = 3, description = 'STANDARD CORP 1000 FORMAT', card_format_type = 4, id_data_length = 35, start_parity = 0, end_parity = 0, site_code_start = 3, site_code_length = 12, card_id_start = 15, card_id_length = 20, is_selected = False), 
        CardFormat(card_format_id = 4, description = 'STANDARD 32 BIT MIFARE FORMAT', card_format_type = 5, id_data_length = 32, start_parity = 0, end_parity = 0, site_code_start = 1, site_code_length = 0, card_id_start = 1, card_id_length = 32, is_selected = False), 
        CardFormat(card_format_id = 5, description = 'Custom', card_format_type = 1, id_data_length = 34, start_parity = 0, end_parity = 0, site_code_start = 1, site_code_length = 0, card_id_start = 2, card_id_length = 32, is_selected = True), 
    ])

def remove_cardformat(apps, schema_editor):
    CardFormat = apps.get_model('hardware', 'CardFormat')
    CardFormat.objects.all().delete()

class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0002_hardware_data'),
    ]

    operations = [
        migrations.RunPython(add_cardformat, reverse_code = remove_cardformat),
    ]
