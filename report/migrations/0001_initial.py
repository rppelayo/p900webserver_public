from __future__ import unicode_literals

from django.db import migrations, models
import django.db.models.deletion
import report.models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="AccessGroupReport",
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
            ],
            options={
                "permissions": (),
            },
        ),
        migrations.CreateModel(
            name="ApiAuditLog",
            fields=[
                (
                    "api_date_time",
                    models.DateTimeField(auto_now=True, verbose_name="API Date"),
                ),
                (
                    "api_record_id",
                    models.SmallIntegerField(
                        default=0, primary_key=True, serialize=False
                    ),
                ),
                ("api_devicetype", models.CharField(blank=True, max_length=15)),
                ("api_deviceid", models.SmallIntegerField(default=0)),
                ("api_card_no", models.CharField(blank=True, max_length=32)),
                (
                    "api_ip_addr",
                    models.GenericIPAddressField(
                        blank=True, null=True, verbose_name="IP Address"
                    ),
                ),
                ("api_name", models.CharField(max_length=80)),
                (
                    "api_old_value",
                    models.TextField(blank=True, verbose_name="Old Value"),
                ),
                (
                    "api_new_value",
                    models.TextField(blank=True, verbose_name="New Value"),
                ),
            ],
            managers=[
                ("objects", report.models.ApiLogManager()),
            ],
        ),
        migrations.CreateModel(
            name="AuditDetails",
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
                    "fieldname",
                    models.CharField(max_length=50, verbose_name="Field Name"),
                ),
                ("old_value", models.TextField(blank=True, verbose_name="Old Value")),
                ("new_value", models.TextField(blank=True, verbose_name="New Value")),
            ],
            managers=[
                ("objects", report.models.AuditDetailsManager()),
            ],
        ),
        migrations.CreateModel(
            name="AuditLog",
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
                    "performed_on",
                    models.DateTimeField(auto_now=True, verbose_name="Audit Date"),
                ),
                (
                    "ip_address",
                    models.GenericIPAddressField(
                        blank=True, null=True, verbose_name="IP Address"
                    ),
                ),
                ("user_id", models.CharField(max_length=50, verbose_name="User ID")),
                (
                    "action_type",
                    models.CharField(blank=True, max_length=50, verbose_name="Type"),
                ),
                (
                    "content_type",
                    models.CharField(
                        blank=True, max_length=30, verbose_name="Active Form"
                    ),
                ),
                (
                    "object_repr",
                    models.CharField(
                        blank=True, max_length=100, verbose_name="Details"
                    ),
                ),
            ],
            managers=[
                ("objects", report.models.AuditLogManager()),
            ],
        ),
        migrations.CreateModel(
            name="CardholderReport",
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
            ],
            options={
                "permissions": (),
            },
        ),
        migrations.CreateModel(
            name="EventReport",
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
            ],
            options={
                "permissions": (),
            },
        ),
        migrations.CreateModel(
            name="MatrixReport",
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
            ],
            options={
                "permissions": (),
            },
        ),
        migrations.CreateModel(
            name="ScriptAuditLog",
            fields=[
                (
                    "date_time",
                    models.DateTimeField(auto_now=True, verbose_name="Script Date"),
                ),
                (
                    "script_record_id",
                    models.SmallIntegerField(
                        default=0, primary_key=True, serialize=False
                    ),
                ),
                ("scriptid", models.SmallIntegerField(default=0)),
                ("status", models.CharField(max_length=20)),
                ("devicetype", models.SmallIntegerField(default=0)),
                ("deviceid", models.SmallIntegerField(default=0)),
                ("card_no", models.CharField(blank=True, max_length=32)),
                ("eventcode", models.SmallIntegerField(default=0)),
                ("scriptname", models.CharField(max_length=80)),
            ],
            managers=[
                ("objects", report.models.ScriptLogManager()),
            ],
        ),
        migrations.AddField(
            model_name="auditdetails",
            name="audit_id",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                to="report.AuditLog",
                verbose_name="Audit ID",
            ),
        ),
    ]
