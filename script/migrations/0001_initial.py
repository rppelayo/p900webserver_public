from __future__ import unicode_literals

import django.core.files.storage
from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="CardReader",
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
                ("card_id", models.CharField(blank=True, max_length=32)),
                ("reader_type", models.SmallIntegerField()),
                ("reader_id", models.SmallIntegerField()),
                ("event_time", models.DateTimeField(default=django.utils.timezone.now)),
            ],
        ),
        migrations.CreateModel(
            name="DestinatedReader",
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
                ("card_id", models.CharField(blank=True, max_length=32)),
                ("destinated_reader_id", models.SmallIntegerField()),
                ("type", models.SmallIntegerField()),
            ],
        ),
        migrations.CreateModel(
            name="Safelist",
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
                    models.CharField(
                        blank=True, max_length=255, null=True, unique=True
                    ),
                ),
                ("ip_addr", models.GenericIPAddressField(unique=True)),
            ],
        ),
        migrations.CreateModel(
            name="Script",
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
                    models.CharField(
                        max_length=255, unique=True, verbose_name="Script Name"
                    ),
                ),
                (
                    "script_path",
                    models.FileField(
                        storage=django.core.files.storage.FileSystemStorage(
                            location="/root/p900webserver/script/import/"
                        ),
                        upload_to="",
                    ),
                ),
                (
                    "script_id",
                    models.IntegerField(unique=True, verbose_name="Script ID"),
                ),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
                (
                    "execution_time",
                    models.DurationField(
                        blank=True, null=True, verbose_name="Execution Time (Sec)"
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="Transaction",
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
                ("reader_id", models.SmallIntegerField()),
                ("card_id", models.CharField(blank=True, max_length=32)),
                ("event_time", models.DateTimeField(default=django.utils.timezone.now)),
                ("access_type", models.SmallIntegerField()),
            ],
        ),
    ]
