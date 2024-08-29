from django.db import models

# Create your models here.

class Notifications(models.Model):
    id = models.AutoField(primary_key = True)
    name = models.CharField(max_length = 50, blank = True)
    description = models.CharField(max_length = 200, blank = True)

    def __str__(self):
        return self.name

class NotificationDetails(models.Model):
    notification_id = models.ForeignKey(Notifications)
    eventtype_id = models.ForeignKey('general.EventType')
    event_source = models.IntegerField()
    source_id = models.IntegerField()
    schedule_id = models.IntegerField()
    method = models.IntegerField(default = 2)