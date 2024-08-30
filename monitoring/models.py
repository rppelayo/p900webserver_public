from django.db import models
from django.utils import timezone
from jsonfield import JSONField

# Create your models here.


class Event(models.Model):
    id = models.IntegerField(primary_key=True)
    cardid = models.CharField(blank=True, max_length=32)
    eventid = models.CharField(blank=True, max_length=3)
    event_time = models.DateTimeField(default=timezone.now)
    detail = models.SmallIntegerField()
    zone = models.SmallIntegerField()
    deviceid = models.SmallIntegerField()
    devicetype = models.SmallIntegerField()
    counter = models.SmallIntegerField()
    fc = models.IntegerField()

    def __str__(self):
        return str(self.id)


class Alarm(models.Model):
    event_id = models.IntegerField(null=True, blank=True)
    event_code = models.CharField(blank=True, max_length=12)
    event_time = models.DateTimeField(default=timezone.now)
    deviceid = models.SmallIntegerField(null=True, blank=True)
    devicetype = models.SmallIntegerField(null=True, blank=True)
    is_acknowledge = models.BooleanField(default=False)
    is_restore = models.BooleanField(default=False)

    def __str__(self):
        return self.event_code


coordinates_dict = {
    "class": "go.GraphLinksModel",
    "nodeDataArray": [],
    "linkDataArray": [],
}


class FloorPlans(models.Model):
    name = models.CharField(max_length=50, unique=True)
    img_path = models.FileField(upload_to="floorplans", null=True, blank=True)
    coordinates = JSONField(default=coordinates_dict)

    def __str__(self):
        return self.name


class FloorPlanIcons(models.Model):
    name = models.CharField(max_length=50)
    device_icons = models.FileField(upload_to="icons")


# coordinates_konva = {"attrs":{"width":"auto","height":"auto"},"className":"Stage","children":[{"attrs":{"draggable": True},"className":"Layer","children":[{"attrs":{"x":50,"y":50,"id":"floorplanImage"},"className":"Image"}]}]}
coordinates_konva = {
    "attrs": {"draggable": True},
    "className": "Layer",
    "children": [
        {
            "attrs": {"x": 0, "y": 0, "id": "floorplanImage", "name": "floorplanImage"},
            "className": "Image",
        }
    ],
}
label_konva = {"attrs": {"name": "labelLayer"}, "className": "Layer", "children": []}


class KonvaFloorPlans(models.Model):
    name = models.CharField(max_length=50, unique=True)
    img_path = models.FileField(upload_to="floorplans", null=True, blank=True)
    coordinates = JSONField(default=coordinates_konva)
    is_main = models.BooleanField(default=False)
    label_coordinates = JSONField(default=label_konva)

    def __str__(self):
        return self.name
