from __future__ import unicode_literals

import django.core.files.storage
import django.core.validators
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("script", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="CardFormat",
            fields=[
                (
                    "card_format_id",
                    models.IntegerField(primary_key=True, serialize=False),
                ),
                ("description", models.CharField(max_length=40)),
                (
                    "card_format_type",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Card Format Type"
                    ),
                ),
                (
                    "id_data_length",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Id Data Length"
                    ),
                ),
                (
                    "start_parity",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Start Parity"
                    ),
                ),
                (
                    "end_parity",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="End Parity"
                    ),
                ),
                (
                    "site_code_start",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Site Code Start"
                    ),
                ),
                (
                    "site_code_length",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Site Code Length"
                    ),
                ),
                (
                    "card_id_start",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Card Id Start"
                    ),
                ),
                (
                    "card_id_length",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Card Id Length"
                    ),
                ),
                ("is_selected", models.NullBooleanField()),
            ],
        ),
        migrations.CreateModel(
            name="Communication",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("host_name", models.CharField(blank=True, max_length=50)),
                ("ip_address", models.CharField(blank=True, max_length=20)),
                ("gateway", models.CharField(blank=True, max_length=20)),
                ("netmask", models.CharField(blank=True, max_length=20)),
                ("mac_address", models.CharField(blank=True, max_length=20)),
            ],
        ),
        migrations.CreateModel(
            name="ControllerGroups",
            fields=[
                (
                    "id",
                    models.AutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "group_id",
                    models.SmallIntegerField(
                        validators=[django.core.validators.MinValueValidator(1)],
                        verbose_name="Group ID",
                    ),
                ),
                ("name", models.CharField(max_length=30, verbose_name="Description")),
                ("description", models.CharField(blank=True, max_length=100)),
            ],
        ),
        migrations.CreateModel(
            name="DeviceInputs",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=50, verbose_name="Name")),
                ("device_zone", models.SmallIntegerField(blank=True, null=True)),
                (
                    "alarm_eventact",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Alarm Activated"
                    ),
                ),
                (
                    "restore_eventact",
                    models.IntegerField(blank=True, null=True, verbose_name="Restore"),
                ),
                (
                    "fault_eventact",
                    models.IntegerField(blank=True, null=True, verbose_name="Fault"),
                ),
                (
                    "global_alarm_eventact",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Global Alarm"
                    ),
                ),
                (
                    "global_restore_eventact",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Global Restore"
                    ),
                ),
                (
                    "global_fault_eventact",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Global Fault"
                    ),
                ),
                ("is_active", models.BooleanField(default=False)),
            ],
        ),
        migrations.CreateModel(
            name="DeviceInputsAction",
            fields=[
                (
                    "id",
                    models.AutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "alarm_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="Alarm Activated Action",
                    ),
                ),
                (
                    "restore_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="Restore Action",
                    ),
                ),
                (
                    "fault_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="Fault ACtion",
                    ),
                ),
                (
                    "alarm_script",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Alarm Activated Script",
                    ),
                ),
                (
                    "restore_script",
                    models.IntegerField(
                        blank=True, default=0, null=True, verbose_name="Restore Script"
                    ),
                ),
                (
                    "fault_script",
                    models.IntegerField(
                        blank=True, default=0, null=True, verbose_name="Fault Script"
                    ),
                ),
                (
                    "alarm_prescript",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Alarm Activated Pre Script",
                    ),
                ),
                (
                    "restore_prescript",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Restore Pre Script",
                    ),
                ),
                (
                    "fault_prescript",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Fault Pre Script",
                    ),
                ),
                (
                    "input_id",
                    models.ForeignKey(
                        default=0,
                        on_delete=django.db.models.deletion.CASCADE,
                        to="hardware.DeviceInputs",
                        verbose_name="Input No",
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="DeviceOutputs",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=50, verbose_name="Name")),
                ("device_zone", models.SmallIntegerField(blank=True, null=True)),
                ("is_active", models.BooleanField(default=False)),
            ],
        ),
        migrations.CreateModel(
            name="DeviceReaders",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=50, verbose_name="Reader Name")),
                (
                    "device_zone",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Zone"
                    ),
                ),
                (
                    "grant_eventact",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Access Grant"
                    ),
                ),
                (
                    "deny_eventact",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Access Denied"
                    ),
                ),
                (
                    "guard_tour_eventact",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Guard Tour"
                    ),
                ),
                (
                    "engineer_eventact",
                    models.IntegerField(blank=True, null=True, verbose_name="Engineer"),
                ),
                (
                    "vip_eventact",
                    models.IntegerField(blank=True, null=True, verbose_name="VIP"),
                ),
                (
                    "management_eventact",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Management"
                    ),
                ),
                (
                    "dotl_eventact",
                    models.IntegerField(blank=True, null=True, verbose_name="DOTL"),
                ),
                (
                    "door_force_eventact",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Door Force Open"
                    ),
                ),
                (
                    "dotl_restore_eventact",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="DOTL Restore Action"
                    ),
                ),
                (
                    "force_open_restore_eventact",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Forced Open Restore Action"
                    ),
                ),
                ("is_active", models.BooleanField(default=False)),
            ],
        ),
        migrations.CreateModel(
            name="DeviceReadersAction",
            fields=[
                (
                    "id",
                    models.AutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "grant_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="Access Grant Action",
                    ),
                ),
                (
                    "deny_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="Access Denied Action",
                    ),
                ),
                (
                    "guard_tour_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="Guard Tour Action",
                    ),
                ),
                (
                    "engineer_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="Engineer Action",
                    ),
                ),
                (
                    "vip_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="VIP Action",
                    ),
                ),
                (
                    "management_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="Management Action",
                    ),
                ),
                (
                    "dotl_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="DOTL Action",
                    ),
                ),
                (
                    "door_force_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="Door Force Open Action",
                    ),
                ),
                (
                    "dotl_restore_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="DOTL Restore Action",
                    ),
                ),
                (
                    "force_open_restore_action",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[(0, "Event Action"), (1, "Script")],
                        default=0,
                        null=True,
                        verbose_name="Forced Open Restore Action",
                    ),
                ),
                (
                    "grant_script",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Access Grant Script",
                    ),
                ),
                (
                    "deny_script",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Access Denied Script",
                    ),
                ),
                (
                    "guard_tour_script",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Guard Tour Script",
                    ),
                ),
                (
                    "engineer_script",
                    models.IntegerField(
                        blank=True, default=0, null=True, verbose_name="Engineer Script"
                    ),
                ),
                (
                    "vip_script",
                    models.IntegerField(
                        blank=True, default=0, null=True, verbose_name="VIP Script"
                    ),
                ),
                (
                    "management_script",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Management Script",
                    ),
                ),
                (
                    "dotl_script",
                    models.IntegerField(
                        blank=True, default=0, null=True, verbose_name="DOTL Script"
                    ),
                ),
                (
                    "door_force_script",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Door Force Open  Script",
                    ),
                ),
                (
                    "dotl_restore_script",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="DOTL Restore Script",
                    ),
                ),
                (
                    "force_open_restore_script",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Forced Open Restore Script",
                    ),
                ),
                (
                    "grant_prescript",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Access Grant Pre Script",
                    ),
                ),
                (
                    "deny_prescript",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Access Denied Pre Script",
                    ),
                ),
                (
                    "guard_tour_prescript",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Guard Tour Pre Script",
                    ),
                ),
                (
                    "engineer_prescript",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Engineer Pre Script",
                    ),
                ),
                (
                    "vip_prescript",
                    models.IntegerField(
                        blank=True, default=0, null=True, verbose_name="VIP Pre Script"
                    ),
                ),
                (
                    "management_prescript",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Management Pre Script",
                    ),
                ),
                (
                    "dotl_prescript",
                    models.IntegerField(
                        blank=True, default=0, null=True, verbose_name="DOTL Pre Script"
                    ),
                ),
                (
                    "door_force_prescript",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Door Force Open Pre Script",
                    ),
                ),
                (
                    "dotl_restore_prescript",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="DOTL Restore Pre Script",
                    ),
                ),
                (
                    "force_open_restore_prescript",
                    models.IntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        verbose_name="Forced Open Restore Pre Script",
                    ),
                ),
                (
                    "reader_id",
                    models.ForeignKey(
                        default=0,
                        on_delete=django.db.models.deletion.CASCADE,
                        to="hardware.DeviceReaders",
                        verbose_name="Reader No",
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="EventAction",
            fields=[
                (
                    "id",
                    models.AutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "name",
                    models.CharField(blank=True, max_length=50, verbose_name="Name"),
                ),
                (
                    "event_action_id",
                    models.SmallIntegerField(
                        unique=True,
                        validators=[
                            django.core.validators.MaxValueValidator(54),
                            django.core.validators.MinValueValidator(1),
                        ],
                        verbose_name="Event Action ID",
                    ),
                ),
                (
                    "reader_command",
                    models.IntegerField(
                        blank=True,
                        choices=[
                            (1, "Arm"),
                            (2, "Unlock"),
                            (3, "Lock"),
                            (4, "Grant Access"),
                            (5, "Isolate"),
                            (6, "Normal"),
                            (7, "Disarm"),
                        ],
                        null=True,
                        verbose_name="Reader Command",
                    ),
                ),
                (
                    "input_command",
                    models.IntegerField(
                        blank=True,
                        choices=[
                            (1, "Arm"),
                            (2, "Disarm"),
                            (3, "Isolate"),
                            (4, "Normal"),
                        ],
                        null=True,
                        verbose_name="Input Command",
                    ),
                ),
                (
                    "output_command",
                    models.IntegerField(
                        blank=True,
                        choices=[
                            (1, "Activate"),
                            (2, "Deactivate"),
                            (3, "Isolate"),
                            (4, "Normal"),
                        ],
                        null=True,
                        verbose_name="Output Command",
                    ),
                ),
                (
                    "send_host_event",
                    models.BooleanField(verbose_name="Send Host Event"),
                ),
                (
                    "send_terminal_event",
                    models.BooleanField(verbose_name="Send Terminal Event"),
                ),
                (
                    "group_id",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        to="hardware.ControllerGroups",
                        verbose_name="Group ID",
                    ),
                ),
                (
                    "script_id",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to="script.Script",
                        to_field="script_id",
                        verbose_name="Script ID",
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="Firmware",
            fields=[
                (
                    "id",
                    models.AutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(blank=True, max_length=255)),
                (
                    "path",
                    models.FileField(
                        storage=django.core.files.storage.FileSystemStorage(
                            location="/root/upload/"
                        ),
                        upload_to="",
                    ),
                ),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name="IconDefinition",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("name", models.CharField(blank=True, max_length=50)),
                ("description", models.CharField(blank=True, max_length=100)),
                ("type", models.SmallIntegerField()),
            ],
        ),
        migrations.CreateModel(
            name="LiftControllerOutputs",
            fields=[
                (
                    "id",
                    models.AutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("reader_no", models.SmallIntegerField(default=0)),
                (
                    "output_id",
                    models.ForeignKey(
                        default=0,
                        on_delete=django.db.models.deletion.CASCADE,
                        to="hardware.DeviceOutputs",
                        verbose_name="Devices",
                    ),
                ),
                (
                    "reader_id",
                    models.ForeignKey(
                        default=0,
                        on_delete=django.db.models.deletion.CASCADE,
                        to="hardware.DeviceReaders",
                        verbose_name="Reader No",
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="ModuleConfig",
            fields=[
                (
                    "id",
                    models.AutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "address",
                    models.IntegerField(blank=True, null=True, verbose_name="Address"),
                ),
                (
                    "status",
                    models.IntegerField(blank=True, null=True, verbose_name="Online"),
                ),
                (
                    "module_id",
                    models.CharField(
                        blank=True, max_length=50, null=True, verbose_name="Module ID"
                    ),
                ),
                (
                    "group_no",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Group No."
                    ),
                ),
                (
                    "is_isolate",
                    models.IntegerField(blank=True, null=True, verbose_name="Isolate"),
                ),
                (
                    "description",
                    models.CharField(
                        blank=True, max_length=40, null=True, verbose_name="Description"
                    ),
                ),
                (
                    "bom_rev",
                    models.CharField(
                        blank=True,
                        max_length=15,
                        null=True,
                        verbose_name="BOM Revision",
                    ),
                ),
                (
                    "test_date",
                    models.CharField(
                        blank=True,
                        max_length=15,
                        null=True,
                        verbose_name="Board Testing Date",
                    ),
                ),
                (
                    "serial_no",
                    models.CharField(
                        blank=True,
                        max_length=15,
                        null=True,
                        verbose_name="Serial Number",
                    ),
                ),
                (
                    "model_no",
                    models.CharField(
                        blank=True,
                        max_length=15,
                        null=True,
                        verbose_name="Model Number",
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="R385config",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                (
                    "device_zone",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Zone"
                    ),
                ),
                (
                    "device_mode",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Mode"
                    ),
                ),
                (
                    "device_keypad",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Keypad"
                    ),
                ),
                (
                    "device_message",
                    models.CharField(
                        blank=True, max_length=256, verbose_name="Message"
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="R385Default",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                (
                    "number",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Number"
                    ),
                ),
                (
                    "message",
                    models.CharField(
                        blank=True, max_length=256, verbose_name="Message"
                    ),
                ),
                (
                    "data",
                    models.CharField(
                        blank=True, max_length=20, null=True, verbose_name="Data"
                    ),
                ),
                (
                    "color",
                    models.CharField(
                        blank=True, max_length=10, null=True, verbose_name="Color"
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="R385Function",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                (
                    "device_zone",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Zone"
                    ),
                ),
                (
                    "fn_number",
                    models.SmallIntegerField(
                        blank=True, null=True, verbose_name="Number"
                    ),
                ),
                (
                    "fn_data",
                    models.CharField(
                        blank=True, max_length=20, null=True, verbose_name="Data"
                    ),
                ),
                (
                    "fn_color",
                    models.CharField(
                        blank=True, max_length=10, null=True, verbose_name="Color"
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="SystemMode",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("name", models.CharField(blank=True, max_length=50)),
                ("information", models.CharField(blank=True, max_length=50)),
            ],
        ),
        migrations.AddField(
            model_name="controllergroups",
            name="input_id",
            field=models.ManyToManyField(
                blank=True, to="hardware.DeviceInputs", verbose_name="All Input Member"
            ),
        ),
        migrations.AddField(
            model_name="controllergroups",
            name="output_id",
            field=models.ManyToManyField(
                blank=True,
                to="hardware.DeviceOutputs",
                verbose_name="All Output Member",
            ),
        ),
        migrations.AddField(
            model_name="controllergroups",
            name="reader_id",
            field=models.ManyToManyField(
                blank=True,
                to="hardware.DeviceReaders",
                verbose_name="All Reader Member",
            ),
        ),
    ]
