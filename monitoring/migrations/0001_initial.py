from __future__ import unicode_literals

from django.db import migrations, models
import django.utils.timezone
import jsonfield.fields


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Alarm",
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
                ("event_id", models.IntegerField(blank=True, null=True)),
                ("event_code", models.CharField(blank=True, max_length=12)),
                ("event_time", models.DateTimeField(default=django.utils.timezone.now)),
                ("deviceid", models.SmallIntegerField(blank=True, null=True)),
                ("devicetype", models.SmallIntegerField(blank=True, null=True)),
                ("is_acknowledge", models.BooleanField(default=False)),
                ("is_restore", models.BooleanField(default=False)),
            ],
        ),
        migrations.CreateModel(
            name="Event",
            fields=[
                ("id", models.IntegerField(primary_key=True, serialize=False)),
                ("cardid", models.CharField(blank=True, max_length=32)),
                ("eventid", models.CharField(blank=True, max_length=3)),
                ("event_time", models.DateTimeField(default=django.utils.timezone.now)),
                ("detail", models.SmallIntegerField()),
                ("zone", models.SmallIntegerField()),
                ("deviceid", models.SmallIntegerField()),
                ("devicetype", models.SmallIntegerField()),
                ("counter", models.SmallIntegerField()),
                ("fc", models.IntegerField()),
            ],
        ),
        migrations.CreateModel(
            name="FloorPlanIcons",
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
                ("name", models.CharField(max_length=50)),
                ("device_icons", models.FileField(upload_to="icons")),
            ],
        ),
        migrations.CreateModel(
            name="FloorPlans",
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
                ("name", models.CharField(max_length=50, unique=True)),
                (
                    "img_path",
                    models.FileField(blank=True, null=True, upload_to="floorplans"),
                ),
                (
                    "coordinates",
                    jsonfield.fields.JSONField(
                        default={
                            "class": "go.GraphLinksModel",
                            "linkDataArray": [],
                            "nodeDataArray": [],
                        }
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="KonvaFloorPlans",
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
                ("name", models.CharField(max_length=50, unique=True)),
                (
                    "img_path",
                    models.FileField(blank=True, null=True, upload_to="floorplans"),
                ),
                (
                    "coordinates",
                    jsonfield.fields.JSONField(
                        default={
                            "attrs": {"draggable": True},
                            "children": [
                                {
                                    "attrs": {
                                        "id": "floorplanImage",
                                        "name": "floorplanImage",
                                        "x": 0,
                                        "y": 0,
                                    },
                                    "className": "Image",
                                }
                            ],
                            "className": "Layer",
                        }
                    ),
                ),
                ("is_main", models.BooleanField(default=False)),
                (
                    "label_coordinates",
                    jsonfield.fields.JSONField(
                        default={
                            "attrs": {"name": "labelLayer"},
                            "children": [],
                            "className": "Layer",
                        }
                    ),
                ),
            ],
        ),
    ]
