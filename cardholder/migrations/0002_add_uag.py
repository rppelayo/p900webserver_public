from __future__ import unicode_literals
from django.core.management import call_command
from django.db import migrations


def add_uag(apps, schema_editor):
    Uag = apps.get_model("cardholder", "Uag")

    uag_instances = [
        Uag(id=str(x), name=f"UAG{x}", description=f"UAG{x}") for x in range(1, 5)
    ] + [Uag(id=str(i)) for i in range(5, 1025)]

    Uag.objects.bulk_create(uag_instances)


def remove_uag(apps, schema_editor):
    Uag = apps.get_model("cardholder", "Uag")

    Uag.objects.filter(id__in=[str(x) for x in range(1, 1025)]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("cardholder", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(add_uag, reverse_code=remove_uag),
    ]
