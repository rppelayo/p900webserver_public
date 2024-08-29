from django.db import models
from jsonfield import JSONField

# Create your models here.

class EventCategories(models.Model):
    id = models.AutoField(primary_key = True)
    name = models.CharField('Name', max_length = 50, blank = True)
    back_color = models.CharField('Background Colour', max_length = 10)
    icon_color = models.CharField('Icon Colour', max_length = 10)
    priority = models.IntegerField(default = 0)
    raise_alert = models.NullBooleanField('Raised Alarm')
    importance_level = models.IntegerField('Alarm Importance Level', null = True, blank = True)
    icon_name = models.CharField('Icon', max_length = 50, blank = True)
    popup = models.BooleanField('Show Toast')
    popup_prop = JSONField(null = True, blank = True)
    alert_sound = models.CharField('Sound File', max_length = 50, blank = True)
    system_categories = models.BooleanField(default = False)
    alert_sound_on = models.NullBooleanField('Alarm Sound On')
    alert_sound_repeat = models.NullBooleanField('Alarm Sound Repeat')
    redirect_floorplan = models.BooleanField('Redirect to Floorplan')
    floorplan_icon_colour1 = models.CharField(max_length = 10, blank = True)
    floorplan_icon_colour2 = models.CharField(max_length = 10, blank = True)

    def __str__(self):
        return self.name

class EventType(models.Model):
    event_source_choices = (
        ('Controller', 'Controller'),
        ('Reader', 'Reader'),
        ('Input', 'Input'),
        ('Output', 'Output'),
        ('AlarmInput', 'AlarmInput'),
        ('Debug', 'Debug'),
        ('Card', 'Card')
    )

    id = models.AutoField(primary_key = True)
    event_category_id = models.ForeignKey(EventCategories, null = True, blank  = True)
    controller_type = models.CharField(max_length = 12, blank = True)
    event_source = models.CharField(choices = event_source_choices,max_length = 12)
    event_code = models.CharField(max_length = 12)
    event_message = models.CharField(max_length = 40, blank = True)
    device_zone = models.SmallIntegerField()
    system_alarm = models.BooleanField(default = False)
    #pre_script = models.IntegerField('Pre Script', null = True, blank = True, default = 0)

    def __str__(self):
        return self.event_message
        
class SecurityAccess(models.Model):
    id = models.AutoField(primary_key = True)
    name = models.CharField(max_length = 50)
    description = models.CharField(max_length = 100)

    def __str__(self):
        return self.name