from __future__ import unicode_literals
from django.db import migrations


def add_schedules(apps, schema_editor):
    Schedules = apps.get_model("setting", "AccessSchedules")
    schedules_data = [
        {"id": 1, "name": "0000-0000"},
        {"id": 2, "name": "0730-1800"},
        {"id": 3, "name": "0730-2359"},
        {"id": 4, "name": "0000-2359"},
    ] + [{"id": i, "name": f"Schedule {i}"} for i in range(5, 129)]
    Schedules.objects.bulk_create([Schedules(**data) for data in schedules_data])


def remove_schedules(apps, schema_editor):
    Schedules = apps.get_model("setting", "AccessSchedules")
    Schedules.objects.filter(id__lte=128).delete()


def create_timing(
    schedule_id, start_hr1, start_min1, end_hr1, end_min1, start_rest=None
):
    return {
        "schedule_id": schedule_id,
        "start_hr1": start_hr1,
        "start_min1": start_min1,
        "end_hr1": end_hr1,
        "end_min1": end_min1,
        **(start_rest or {}),
    }


def add_timings(apps, schema_editor):
    Timings = apps.get_model("setting", "AccessSchedulesTimings")
    timings_data = (
        [create_timing(1, 0, 0, 0, 0) for w in range(1, 9)]
        + [create_timing(2, 7, 30, 18, 0) for i in range(9, 17)]
        + [create_timing(3, 7, 30, 23, 59) for j in range(17, 25)]
        + [create_timing(4, 0, 0, 23, 59) for k in range(25, 33)]
    )
    Timings.objects.bulk_create([Timings(**data) for data in timings_data])


def remove_timings(apps, schema_editor):
    Timings = apps.get_model("setting", "AccessSchedulesTimings")
    Timings.objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [
        ("setting", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(add_schedules, reverse_code=remove_schedules),
        migrations.RunPython(add_timings, reverse_code=remove_timings),
    ]
