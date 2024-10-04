from __future__ import unicode_literals

import django.contrib.postgres.fields
import django.core.validators
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("hardware", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Cardholder",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("ch_name", models.CharField(blank=True, max_length=100)),
                ("cardholder_no", models.CharField(blank=True, max_length=12)),
                (
                    "card_id",
                    models.IntegerField(blank=True, null=True, verbose_name="Card ID"),
                ),
            ],
        ),
        migrations.CreateModel(
            name="CardholderCard",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("csn", models.CharField(blank=True, max_length=32, unique=True)),
                ("pin", models.IntegerField(blank=True, null=True)),
                (
                    "status",
                    models.SmallIntegerField(
                        blank=True,
                        choices=[
                            (1, "Normal"),
                            (2, "Blacklisted"),
                            (3, "Inactive"),
                            (4, "Tracing"),
                        ],
                        null=True,
                    ),
                ),
                ("function_code", models.SmallIntegerField(blank=True, null=True)),
                ("uag1", models.SmallIntegerField(blank=True, null=True)),
                ("uag2", models.SmallIntegerField(blank=True, null=True)),
                ("uag3", models.SmallIntegerField(blank=True, null=True)),
                ("uag4", models.SmallIntegerField(blank=True, null=True)),
                ("exp_day", models.SmallIntegerField(blank=True, null=True)),
                ("exp_month", models.SmallIntegerField(blank=True, null=True)),
                ("exp_year", models.SmallIntegerField(blank=True, null=True)),
                ("exp_hour", models.SmallIntegerField(blank=True, null=True)),
                ("exp_minute", models.SmallIntegerField(blank=True, null=True)),
                ("start_day", models.SmallIntegerField(blank=True, null=True)),
                ("start_month", models.SmallIntegerField(blank=True, null=True)),
                ("start_year", models.SmallIntegerField(blank=True, null=True)),
                ("start_hour", models.SmallIntegerField(blank=True, null=True)),
                ("start_minute", models.SmallIntegerField(blank=True, null=True)),
                ("lag", models.SmallIntegerField(blank=True, default=0, null=True)),
                ("apb_one", models.SmallIntegerField(blank=True, default=0, null=True)),
                ("apb_two", models.SmallIntegerField(blank=True, default=0, null=True)),
                (
                    "version",
                    models.SmallIntegerField(
                        blank=True,
                        default=0,
                        null=True,
                        validators=[
                            django.core.validators.MinValueValidator(0),
                            django.core.validators.MaxValueValidator(65535),
                        ],
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="Department",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=50)),
                ("description", models.CharField(blank=True, max_length=50)),
            ],
        ),
        migrations.CreateModel(
            name="Mlg",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=50)),
                ("description", models.CharField(blank=True, max_length=200)),
            ],
        ),
        migrations.CreateModel(
            name="MlgSettings",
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
                    "mlg_id",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        to="cardholder.Mlg",
                        verbose_name="MLG",
                    ),
                ),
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
            name="Uag",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=30)),
                ("description", models.CharField(blank=True, max_length=50)),
            ],
        ),
        migrations.CreateModel(
            name="UagSchedule",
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
                    "reader_schedule",
                    django.contrib.postgres.fields.ArrayField(
                        base_field=models.SmallIntegerField(), size=None
                    ),
                ),
                (
                    "uag_id",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE, to="cardholder.Uag"
                    ),
                ),
            ],
        ),
        migrations.AddField(
            model_name="department",
            name="uags",
            field=models.ManyToManyField(to="cardholder.Uag"),
        ),
        migrations.AddField(
            model_name="cardholdercard",
            name="mlg",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                to="cardholder.Mlg",
            ),
        ),
        migrations.AddField(
            model_name="cardholder",
            name="department_id",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                to="cardholder.Department",
                verbose_name="Department",
            ),
        ),
    ]
