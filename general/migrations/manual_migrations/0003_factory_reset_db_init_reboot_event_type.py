from __future__ import unicode_literals

from django.db import migrations


def update_or_create_eventtype(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")

    EventType.objects.filter(event_code="20", event_source="Controller").update(
        event_message="Factory Reset"
    )

    EventType.objects.update_or_create(
        event_code="71",
        event_source="Controller",
        defaults={"event_message": "DB Initialized"},
    )

    EventType.objects.update_or_create(
        event_code="72", event_source="Controller", defaults={"event_message": "Reboot"}
    )


class Migration(migrations.Migration):

    dependencies = [
        ("general", "0002_add_categories_event_types"),
    ]

    operations = [
        migrations.RunPython(update_or_create_eventtype),
    ]
