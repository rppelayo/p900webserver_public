from __future__ import unicode_literals
from django.contrib.auth.hashers import make_password
from django.db import migrations
from django.utils import timezone


def add_manager(apps, schema_editor):
    User = apps.get_model("useracc", "Users")
    PasswordHistory = apps.get_model("useracc", "PasswordHistory")
    manager = User.objects.create(
        login_id="manager",
        idletime_logout=0,
        is_superuser=True,
        login_retry=0,
        login_retry_limit=10,
        password_expiry_days=90,
        password_warning_days=14,
        pw_changedon=timezone.now(),
        password=make_password("0123456789ab"),
    )
    PasswordHistory.objects.create(user=manager, password=manager.password)


def remove_manager(apps, schema_editor):
    User = apps.get_model("useracc", "Users")
    User.objects.filter(login_id="manager").delete()


def add_users(apps, schema_editor):
    User = apps.get_model("useracc", "Users")
    PasswordHistory = apps.get_model("useracc", "PasswordHistory")
    users_data = [
        {
            "login_id": "user1",
            "idletime_logout": 0,
            "is_superuser": True,
            "login_retry": 0,
            "login_retry_limit": 5,
            "password_expiry_days": 90,
            "password_warning_days": 14,
            "pw_changedon": timezone.now(),
            "password": make_password("0123456789ab"),
        },
        {
            "login_id": "user2",
            "idletime_logout": 0,
            "is_superuser": True,
            "login_retry": 0,
            "login_retry_limit": 5,
            "password_expiry_days": 90,
            "password_warning_days": 14,
            "pw_changedon": timezone.now(),
            "password": make_password("0123456789ab"),
        },
        {
            "login_id": "user3",
            "idletime_logout": 0,
            "is_superuser": True,
            "login_retry": 0,
            "login_retry_limit": 5,
            "password_expiry_days": 90,
            "password_warning_days": 14,
            "pw_changedon": timezone.now(),
            "password": make_password("0123456789ab"),
        },
        {
            "login_id": "user4",
            "idletime_logout": 0,
            "is_superuser": True,
            "login_retry": 0,
            "login_retry_limit": 5,
            "password_expiry_days": 90,
            "password_warning_days": 14,
            "pw_changedon": timezone.now(),
            "password": make_password("0123456789ab"),
        },
        {
            "login_id": "user5",
            "idletime_logout": 0,
            "is_superuser": True,
            "login_retry": 0,
            "login_retry_limit": 5,
            "password_expiry_days": 90,
            "password_warning_days": 14,
            "pw_changedon": timezone.now(),
            "password": make_password("0123456789ab"),
        },
    ]
    users = User.objects.bulk_create([User(**data) for data in users_data])
    PasswordHistory.objects.bulk_create(
        [PasswordHistory(user=user, password=user.password) for user in users]
    )


def remove_users(apps, schema_editor):
    User = apps.get_model("useracc", "Users")
    User.objects.filter(
        login_id__in=["user1", "user2", "user3", "user4", "user5"]
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("useracc", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(add_manager, reverse_code=remove_manager),
        migrations.RunPython(add_users, reverse_code=remove_users),
    ]
