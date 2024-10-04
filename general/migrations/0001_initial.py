from __future__ import unicode_literals

from django.db import migrations, models
import django.db.models.deletion
import jsonfield.fields


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="EventCategories",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                (
                    "name",
                    models.CharField(blank=True, max_length=50, verbose_name="Name"),
                ),
                (
                    "back_color",
                    models.CharField(max_length=10, verbose_name="Background Colour"),
                ),
                (
                    "icon_color",
                    models.CharField(max_length=10, verbose_name="Icon Colour"),
                ),
                ("priority", models.IntegerField(default=0)),
                ("raise_alert", models.NullBooleanField(verbose_name="Raised Alarm")),
                (
                    "importance_level",
                    models.IntegerField(
                        blank=True, null=True, verbose_name="Alarm Importance Level"
                    ),
                ),
                (
                    "icon_name",
                    models.CharField(blank=True, max_length=50, verbose_name="Icon"),
                ),
                ("popup", models.BooleanField(verbose_name="Show Toast")),
                ("popup_prop", jsonfield.fields.JSONField(blank=True, null=True)),
                (
                    "alert_sound",
                    models.CharField(
                        blank=True, max_length=50, verbose_name="Sound File"
                    ),
                ),
                ("system_categories", models.BooleanField(default=False)),
                (
                    "alert_sound_on",
                    models.NullBooleanField(verbose_name="Alarm Sound On"),
                ),
                (
                    "alert_sound_repeat",
                    models.NullBooleanField(verbose_name="Alarm Sound Repeat"),
                ),
                (
                    "redirect_floorplan",
                    models.BooleanField(verbose_name="Redirect to Floorplan"),
                ),
                ("floorplan_icon_colour1", models.CharField(blank=True, max_length=10)),
                ("floorplan_icon_colour2", models.CharField(blank=True, max_length=10)),
            ],
        ),
        migrations.CreateModel(
            name="EventType",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("controller_type", models.CharField(blank=True, max_length=12)),
                (
                    "event_source",
                    models.CharField(
                        choices=[
                            ("Controller", "Controller"),
                            ("Reader", "Reader"),
                            ("Input", "Input"),
                            ("Output", "Output"),
                            ("AlarmInput", "AlarmInput"),
                            ("Debug", "Debug"),
                            ("Card", "Card"),
                        ],
                        max_length=12,
                    ),
                ),
                ("event_code", models.CharField(max_length=12)),
                ("event_message", models.CharField(blank=True, max_length=40)),
                ("device_zone", models.SmallIntegerField()),
                ("system_alarm", models.BooleanField(default=False)),
                (
                    "event_category_id",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        to="general.EventCategories",
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="SecurityAccess",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=50)),
                ("description", models.CharField(max_length=100)),
            ],
        ),
    ]
