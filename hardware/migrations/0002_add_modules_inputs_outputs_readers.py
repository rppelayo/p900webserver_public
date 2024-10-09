from __future__ import unicode_literals
from django.core.management import call_command
from django.db import migrations


def add_inputs(apps, schema_editor):
    DeviceInputs = apps.get_model("hardware", "DeviceInputs")
    new_inputs = [DeviceInputs(name=f"Input {i}", device_zone=i) for i in range(1, 449)]
    DeviceInputs.objects.bulk_create(new_inputs)


def delete_inputs(apps, schema_editor):
    DeviceInputs = apps.get_model("hardware", "DeviceInputs")
    DeviceInputs.objects.all().delete()


def add_outputs(apps, schema_editor):
    DeviceOutputs = apps.get_model("hardware", "DeviceOutputs")
    new_outputs = [
        DeviceOutputs(name=f"Output {i}", device_zone=i) for i in range(1, 353)
    ]
    DeviceOutputs.objects.bulk_create(new_outputs)


def delete_outputs(apps, schema_editor):
    DeviceOutputs = apps.get_model("hardware", "DeviceOutputs")
    DeviceOutputs.objects.all().delete()


def add_readers(apps, schema_editor):
    DeviceReaders = apps.get_model("hardware", "DeviceReaders")
    new_readers = [
        DeviceReaders(name=f"Reader {i}", device_zone=i) for i in range(1, 129)
    ]
    DeviceReaders.objects.bulk_create(new_readers)


def delete_readers(apps, schema_editor):
    DeviceReaders = apps.get_model("hardware", "DeviceReaders")
    DeviceReaders.objects.all().delete()


def add_systemmodes(apps, schema_editor):
    SystemMode = apps.get_model("hardware", "SystemMode")
    SystemMode.objects.bulk_create(
        [
            SystemMode(name="Operation mode", information="Primary"),
            SystemMode(name="PCB Version", information="P900ST-V5-20Sep23"),
            SystemMode(name="Kernal Version", information="4.1.18"),
            SystemMode(name="RootSystem Version", information="3.0.0"),
            SystemMode(name="API Version", information="3.0.0"),
            SystemMode(name="WebServer Version", information="3.0.23"),
            SystemMode(name="LSS Mode", information="Enable"),
            SystemMode(name="OSDP Mode", information="Disable"),
            SystemMode(name="Default Factory Setting", information="Disable"),
        ]
    )


def delete_systemmodes(apps, schema_editor):
    SystemMode = apps.get_model("hardware", "SystemMode")
    SystemMode.objects.all().delete()


def add_cardformats(apps, schema_editor):
    CardFormat = apps.get_model("hardware", "CardFormat")
    CardFormat.objects.bulk_create(
        [
            CardFormat(
                card_format_id=1,
                description="STANDARD HID 26 BIT FORMAT",
                card_format_type=2,
                id_data_length=26,
                start_parity=12,
                end_parity=12,
                site_code_start=2,
                site_code_length=8,
                card_id_start=10,
                card_id_length=16,
                is_selected=False,
            ),
            CardFormat(
                card_format_id=2,
                description="STANDARD HID 37 BIT (H10302) FORMAT",
                card_format_type=3,
                id_data_length=37,
                start_parity=18,
                end_parity=18,
                site_code_start=0,
                site_code_length=0,
                card_id_start=2,
                card_id_length=35,
                is_selected=False,
            ),
            CardFormat(
                card_format_id=3,
                description="STANDARD CORP 1000 FORMAT",
                card_format_type=4,
                id_data_length=35,
                start_parity=0,
                end_parity=0,
                site_code_start=3,
                site_code_length=12,
                card_id_start=15,
                card_id_length=20,
                is_selected=False,
            ),
            CardFormat(
                card_format_id=4,
                description="STANDARD 32 BIT MIFARE FORMAT",
                card_format_type=5,
                id_data_length=32,
                start_parity=0,
                end_parity=0,
                site_code_start=1,
                site_code_length=0,
                card_id_start=1,
                card_id_length=32,
                is_selected=False,
            ),
            CardFormat(
                card_format_id=5,
                description="Custom",
                card_format_type=1,
                id_data_length=34,
                start_parity=0,
                end_parity=0,
                site_code_start=1,
                site_code_length=0,
                card_id_start=2,
                card_id_length=32,
                is_selected=True,
            ),
        ]
    )


def delete_cardformats(apps, schema_editor):
    CardFormat = apps.get_model("hardware", "CardFormat")
    CardFormat.objects.all().delete()


def add_r385default(apps, schema_editor):
    R385Default = apps.get_model("hardware", "R385Default")
    R385Default.objects.bulk_create(
        [
            R385Default(
                id=1,
                number=0,
                message="WebENTRA Reader Series **** 200 Characters User Configurable Message **** SEASONS GREETINGS **** Touchscreen Scrambled Keypad **** 16 User Configurable Function Keys **** 2 x SAM Support ****",
                data="",
                color="",
            ),
            R385Default(id=2, number=1, message="", data="Lights On", color="#6ec393"),
            R385Default(id=3, number=2, message="", data="Lights Off", color="#92d050"),
            R385Default(id=4, number=3, message="", data="Aircon On", color="#1b75bb"),
            R385Default(id=5, number=4, message="", data="Aircon Off", color="#27a9e1"),
            R385Default(id=6, number=5, message="", data="Clock In", color="#6a61ab"),
            R385Default(id=7, number=6, message="", data="Clock In", color="#5c80c0"),
            R385Default(id=8, number=7, message="", data="Function A", color="#ee4647"),
            R385Default(id=9, number=8, message="", data="Function B", color="#ec9850"),
            R385Default(id=10, number=9, message="", data="Lights On", color="#6ec393"),
            R385Default(
                id=11, number=10, message="", data="Lights Off", color="#92d050"
            ),
            R385Default(
                id=12, number=11, message="", data="Aircon On", color="#1b75bb"
            ),
            R385Default(
                id=13, number=12, message="", data="Aircon Off", color="#27a9e1"
            ),
            R385Default(id=14, number=13, message="", data="Clock In", color="#6a61ab"),
            R385Default(id=15, number=14, message="", data="Clock In", color="#5c80c0"),
            R385Default(
                id=16, number=15, message="", data="Function C", color="#ee4647"
            ),
            R385Default(
                id=17, number=16, message="", data="Function D", color="#ec9850"
            ),
        ]
    )


def delete_r385default(apps, schema_editor):
    R385Default = apps.get_model("hardware", "R385Default")
    R385Default.objects.all().delete()


def add_modules(apps, schema_editor):
    ModuleConfig = apps.get_model("hardware", "ModuleConfig")
    new_modules = [ModuleConfig(id=i, address=0x80 + i) for i in range(1, 16)]
    ModuleConfig.objects.bulk_create(new_modules)


def delete_modules(apps, schema_editor):
    ModuleConfig = apps.get_model("hardware", "ModuleConfig")
    ModuleConfig.objects.all().delete()


def add_groups(apps, schema_editor):
    ControllerGroups = apps.get_model("hardware", "ControllerGroups")
    ControllerGroups.objects.bulk_create(
        [
            ControllerGroups(
                group_id=51, name="Acknowledge Group", description="Acknowledge Group"
            ),
            ControllerGroups(
                group_id=52, name="Reset Group", description="Reset Group"
            ),
            ControllerGroups(group_id=53, name="Fire Group", description="Fire Group"),
            ControllerGroups(
                group_id=54, name="Tamper Group", description="Tamper Group"
            ),
        ]
    )


def delete_groups(apps, schema_editor):
    ControllerGroups = apps.get_model("hardware", "ControllerGroups")
    ControllerGroups.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("hardware", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(add_inputs, delete_inputs),
        migrations.RunPython(add_outputs, delete_outputs),
        migrations.RunPython(add_readers, delete_readers),
        migrations.RunPython(add_systemmodes, delete_systemmodes),
        migrations.RunPython(add_cardformats, delete_cardformats),
        migrations.RunPython(add_r385default, delete_r385default),
        migrations.RunPython(add_modules, delete_modules),
        migrations.RunPython(add_groups, delete_groups),
    ]
