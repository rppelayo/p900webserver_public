from django.db import models
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils import timezone

import_storage = FileSystemStorage(location=settings.SCRIPT_UPLOAD_STORAGE)


class Script(models.Model):
    name = models.CharField("Script Name", max_length=255, unique=True)
    script_path = models.FileField(storage=import_storage)
    script_id = models.IntegerField("Script ID", unique=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    execution_time = models.DurationField("Execution Time (Sec)", null=True, blank=True)

    def __str__(self):
        return self.name


class Safelist(models.Model):
    name = models.CharField(max_length=255, unique=True, null=True, blank=True)
    ip_addr = models.GenericIPAddressField(unique=True)

    def __str__(self):
        return self.ip_addr


class CardReader(models.Model):
    card_id = models.CharField(blank=True, max_length=32)
    reader_type = models.SmallIntegerField()
    reader_id = models.SmallIntegerField()
    event_time = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.card_id


class Transaction(models.Model):
    reader_id = models.SmallIntegerField()
    card_id = models.CharField(blank=True, max_length=32)
    event_time = models.DateTimeField(default=timezone.now)
    access_type = models.SmallIntegerField()

    def __str__(self):
        return self.card_id


class DestinatedReader(models.Model):
    card_id = models.CharField(blank=True, max_length=32)
    destinated_reader_id = models.SmallIntegerField()
    type = models.SmallIntegerField()

    def __str__(self):
        return self.card_id
