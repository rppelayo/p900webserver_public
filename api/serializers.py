from rest_framework import serializers
from general.models import EventType
from hardware.models import DeviceReaders

class EventTypeSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = EventType
        fields = ("id", "event_source", "event_code", "event_message")
        

class DeviceReadersSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeviceReaders
        fields = ("id", "name", "device_zone")