from __future__ import unicode_literals

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("general", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="NotificationDetails",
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
                ("event_source", models.IntegerField()),
                ("source_id", models.IntegerField()),
                ("schedule_id", models.IntegerField()),
                ("method", models.IntegerField(default=2)),
                (
                    "eventtype_id",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        to="general.EventType",
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="Notifications",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("name", models.CharField(blank=True, max_length=50)),
                ("description", models.CharField(blank=True, max_length=200)),
            ],
        ),
        migrations.AddField(
            model_name="notificationdetails",
            name="notification_id",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                to="notification.Notifications",
            ),
        ),
    ]
