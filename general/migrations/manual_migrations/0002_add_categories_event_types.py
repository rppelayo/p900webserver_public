from __future__ import unicode_literals
from django.core.management import call_command
from django.db import migrations, models


def add_categories(apps, schema_editor):
    EventCategories = apps.get_model("general", "EventCategories")
    EventCategories.objects.bulk_create(
        [
            EventCategories(
                id=0,
                name="unknown",
                back_color="100",
                icon_color="100",
                priority=3,
                raise_alert=False,
                icon_name="",
                popup=False,
                alert_sound="",
                system_categories=True,
                redirect_floorplan=False,
            ),
            EventCategories(
                id=1,
                name="Normal",
                back_color="#008300",
                icon_color="#ffffff",
                priority=0,
                raise_alert=False,
                importance_level=0,
                icon_name="fa-check",
                popup=False,
                popup_prop='{"CloseButton":false,"AddBehavior":false,"Debug":false,"Type":"success","Position":"toast-top-right","ShowDuration":1000,"HideDuration":1000,"TimeOut":1000,"ExtTimeOut":1000}',
                alert_sound="Select..",
                system_categories=False,
                redirect_floorplan=False,
            ),
            EventCategories(
                id=2,
                name="Alarm",
                back_color="#dd2d2d",
                icon_color="#ffffff",
                priority=0,
                raise_alert=True,
                importance_level=10,
                icon_name="fa-exclamation-circle",
                popup=False,
                popup_prop='{"CloseButton":true,"AddBehavior":false,"Debug":false,"Type":"warning","Position":"toast-top-right","ShowDuration":1000,"HideDuration":1000,"TimeOut":3000,"ExtTimeOut":1000}',
                alert_sound="Beeb2.mp3",
                system_categories=False,
                redirect_floorplan=True,
            ),
            EventCategories(
                id=3,
                name="Fault",
                back_color="#0004de",
                icon_color="#ffffff",
                priority=0,
                raise_alert=False,
                importance_level=0,
                icon_name="fa-exclamation",
                popup=True,
                popup_prop='{"CloseButton":false,"AddBehavior":false,"Debug":false,"Type":"info","Position":"toast-top-right","ShowDuration":1000,"HideDuration":1000,"TimeOut":0,"ExtTimeOut":1000}',
                alert_sound="Select..",
                system_categories=False,
                redirect_floorplan=False,
            ),
            EventCategories(
                id=4,
                name="GuardTour",
                back_color="#110000",
                icon_color="#110000",
                priority=5,
                raise_alert=False,
                importance_level=0,
                icon_name="",
                popup=False,
                alert_sound="Select..",
                system_categories=True,
                redirect_floorplan=False,
            ),
            EventCategories(
                id=5,
                name="Restoration",
                back_color="#377a22",
                icon_color="#ffffff",
                priority=0,
                raise_alert=False,
                importance_level=0,
                icon_name="fa-thumbs-up",
                popup=False,
                popup_prop='{"CloseButton":false,"AddBehavior":false,"Debug":false,"Type":"success","Position":"toast-top-right","ShowDuration":1000,"HideDuration":1000,"TimeOut":1000,"ExtTimeOut":1000}',
                alert_sound="Select..",
                system_categories=True,
                redirect_floorplan=False,
            ),
            EventCategories(
                id=6,
                name="Custom Acknowledge",
                back_color="#ff0000",
                icon_color="#ffffff",
                priority=0,
                raise_alert=False,
                importance_level=0,
                icon_name="fa-exclamation-triangle",
                popup=True,
                popup_prop='{"CloseButton":true,"AddBehavior":false,"Debug":false,"Type":"warning","Position":"toast-top-full-width","ShowDuration":1000,"HideDuration":1000,"TimeOut":0,"ExtTimeOut":1000}',
                alert_sound="Select..",
                system_categories=False,
                redirect_floorplan=False,
            ),
            EventCategories(
                id=7,
                name="Access Revoke",
                back_color="#ff0000",
                icon_color="#ffffff",
                priority=0,
                raise_alert=False,
                importance_level=0,
                icon_name="fa-exclamation-triangle",
                popup=True,
                popup_prop='{"CloseButton":true,"AddBehavior":false,"Debug":false,"Type":"error","Position":"toast-top-right","ShowDuration":1000,"HideDuration":1000,"TimeOut":0,"ExtTimeOut":1000}',
                alert_sound="Select..",
                system_categories=False,
                redirect_floorplan=False,
            ),
        ]
    )


def remove_categories(apps, schema_editor):
    EventCategories = apps.get_model("general", "EventCategories")
    EventCategories.objects.all().delete()


def add_event_types_card(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventCategories = apps.get_model("general", "EventCategories")
    category1 = EventCategories.objects.get(pk=1)
    category2 = EventCategories.objects.get(pk=2)
    category3 = EventCategories.objects.get(pk=3)
    category4 = EventCategories.objects.get(pk=4)

    EventType.objects.bulk_create(
        [
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="01",
                event_message="Access Granted",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Card",
                event_code="02",
                event_message="Access Denied",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category2,
                event_source="Card",
                event_code="03",
                event_message="Antipassback",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category3,
                event_source="Card",
                event_code="04",
                event_message="Invalid Access",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Card",
                event_code="05",
                event_message="Invalid Card",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Card",
                event_code="06",
                event_message="Invalid PIN",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category4,
                event_source="Card",
                event_code="0B",
                event_message="Guide Tour",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="0C",
                event_message="Always Open",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="0D",
                event_message="Always Closed",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category2,
                event_source="Card",
                event_code="0F",
                event_message="Pin Duress",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="18",
                event_message="Multi Door",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="59",
                event_message="Multi Card Access Grant",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Card",
                event_code="5A",
                event_message="Multi Card Time Out",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Card",
                event_code="5B",
                event_message="Multi Card Access Denied Other",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Card",
                event_code="5C",
                event_message="Multi Card Access Denied",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="60",
                event_message="InsAccGranted",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="61",
                event_message="InsAddCard",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="62",
                event_message="InsUpdateCard",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="63",
                event_message="InsPinUpdated",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="64",
                event_message="InsPinUpdatedFail",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="81",
                event_message="AG(PinOnly)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="82",
                event_message="AD(PinOnly)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category2,
                event_source="Card",
                event_code="83",
                event_message="APB(PinOnly)",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category3,
                event_source="Card",
                event_code="84",
                event_message="IA(PinOnly)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Card",
                event_code="85",
                event_message="IC(PinOnly)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Card",
                event_code="86",
                event_message="PI(PinOnly)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category4,
                event_source="Card",
                event_code="8B",
                event_message="GT(PinOnly)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="8C",
                event_message="AC(PinOnly)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Card",
                event_code="8D",
                event_message="AO(PinOnly)",
                device_zone=1,
                system_alarm=False,
            ),
        ]
    )


def remove_event_types_card(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventType.objects.filter(event_source="Card").delete()


def add_event_types_controller(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventCategories = apps.get_model("general", "EventCategories")
    category1 = EventCategories.objects.get(pk=1)
    category2 = EventCategories.objects.get(pk=2)
    category3 = EventCategories.objects.get(pk=3)

    EventType.objects.bulk_create(
        [
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="11",
                event_message="NormalPower+BatteryChargeMode",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="12",
                event_message="LowPower+NoBatteryChargeMode",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="13",
                event_message="POE+NoBatteryChargeMode",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="14",
                event_message="ACU Battery Fail",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="15",
                event_message="ACU Battery Off",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="16",
                event_message="SAM Not Inserted",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="17",
                event_message="SAM OK",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Controller",
                event_code="18",
                event_message="SAM Error",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="19",
                event_message="TCP/IP Connection Disconnected",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="20",
                event_message="Factory Reset",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="21",
                event_message="Power Reset ON",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="23",
                event_message="Login User2",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="24",
                event_message="Logout User2",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="25",
                event_message="Login User3",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="26",
                event_message="Logout User3",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="27",
                event_message="Login User4",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="28",
                event_message="Logout User4",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="29",
                event_message="Login User5",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="2A",
                event_message="Logout User5",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Controller",
                event_code="2B",
                event_message="ETH1 Disconnected",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Controller",
                event_code="2C",
                event_message="ETH2 Disconnected",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="2D",
                event_message="ETH1 Reconnected",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="2E",
                event_message="ETH2 Reconnected",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="31",
                event_message="Login Manager",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="32",
                event_message="Login User1",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="33",
                event_message="Logout Manager",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="34",
                event_message="Logout User1",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="39",
                event_message="ACU Fire Alarm Restored",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category2,
                event_source="Controller",
                event_code="3A",
                event_message="ACU Fire Alarm Activated",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="3B",
                event_message="ACU Battery Normal",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category2,
                event_source="Controller",
                event_code="3C",
                event_message="ACU Battery Low",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="3D",
                event_message="ACU AC Fail Restored",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category2,
                event_source="Controller",
                event_code="3E",
                event_message="ACU AC Fail Activated",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="3F",
                event_message="User Alarm Ack",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="40",
                event_message="User Alarm Reset",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category2,
                event_source="Controller",
                event_code="42",
                event_message="ACU Tamper Activated",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="43",
                event_message="ACU Tamper Restored",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Controller",
                event_code="51",
                event_message="GEA Send Failure",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="52",
                event_message="CGI Protection ON",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="53",
                event_message="CGI Protection OFF",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="71",
                event_message="DB Initialized",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="72",
                event_message="Reboot",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="99",
                event_message="ACU EA Ack",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="9A",
                event_message="ACU EA Reset",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="9B",
                event_message="ACU EA Fire Activated",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="9C",
                event_message="ACU EA Tamper",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Controller",
                event_code="9D",
                event_message="ACU EA Fire Restored",
                device_zone=1,
                system_alarm=False,
            ),
        ]
    )


def remove_event_types_controller(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventType.objects.filter(event_source="Controller").delete()


def add_event_types_input(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventCategories = apps.get_model("general", "EventCategories")
    category1 = EventCategories.objects.get(pk=1)
    category2 = EventCategories.objects.get(pk=2)
    category3 = EventCategories.objects.get(pk=3)

    batch_size = 300
    new_events = []

    for i in range(1, 449):

        new_events.extend(
            [
                EventType(
                    event_category_id=category2,
                    event_source="Input",
                    event_code="11",
                    event_message=f"Input {i} Activated",
                    device_zone=i,
                    system_alarm=True,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Input",
                    event_code="21",
                    event_message=f"Input {i} Restored",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category3,
                    event_source="Input",
                    event_code="49",
                    event_message=f"Input {i} OC Activated",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category3,
                    event_source="Input",
                    event_code="51",
                    event_message=f"Input {i} SC Activated",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Input",
                    event_code="79",
                    event_message=f"Input {i} OC Restored",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Input",
                    event_code="81",
                    event_message=f"Input {i} SC Restored",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Input",
                    event_code="91",
                    event_message=f"Event Action Input {i} Fault",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category2,
                    event_source="Input",
                    event_code="92",
                    event_message=f"Event Action Input {i} Activated",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Input",
                    event_code="93",
                    event_message=f"Event Action Input {i} Restored",
                    device_zone=i,
                    system_alarm=False,
                ),
            ]
        )

        if i % batch_size == 0:
            EventType.objects.bulk_create(new_events)
            new_events = []

    if new_events:
        EventType.objects.bulk_create(new_events)


def remove_event_types_input(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventType.objects.filter(event_source="Input").delete()


def add_event_types_output(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventCategories = apps.get_model("general", "EventCategories")
    category1 = EventCategories.objects.get(pk=1)

    EventType.objects.bulk_create(
        [
            EventType(
                event_category_id=category1,
                event_source="Output",
                event_code="94",
                event_message="Output Activate(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Output",
                event_code="95",
                event_message="Output Deactivate(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
        ]
    )


def remove_event_types_output(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventType.objects.filter(event_source="Output").delete()


def add_event_types_reader(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventCategories = apps.get_model("general", "EventCategories")
    category1 = EventCategories.objects.get(pk=1)
    category2 = EventCategories.objects.get(pk=2)
    category3 = EventCategories.objects.get(pk=3)

    EventType.objects.bulk_create(
        [
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="01",
                event_message="Access Granted",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="06",
                event_message="Invalid PIN",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="0C",
                event_message="Reader Unlock",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="0D",
                event_message="Reader Lock",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category2,
                event_source="Reader",
                event_code="0F",
                event_message="Pin Duress",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category2,
                event_source="Reader",
                event_code="10",
                event_message="Reader Tamper Activated",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category2,
                event_source="Reader",
                event_code="17",
                event_message="DOTL Activated",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category2,
                event_source="Reader",
                event_code="18",
                event_message="Door Force Open Activated",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="19",
                event_message="Exit Button Activated",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Reader",
                event_code="1A",
                event_message="Door Contact OC Activated",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Reader",
                event_code="1B",
                event_message="Door Contact SC Activated",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Reader",
                event_code="1D",
                event_message="Exit Button OC Buttton",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Reader",
                event_code="1E",
                event_message="Exit Button SC Activated",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="25",
                event_message="Reader Tamper Restored",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="27",
                event_message="DOLT Restored",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="28",
                event_message="Door Force Restored",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="29",
                event_message="Exit Button  Restored",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="2A",
                event_message="Door Contact OC Restored",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="2B",
                event_message="Door Contact SC Restored",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="2D",
                event_message="Exit Button OC Restored",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="2E",
                event_message="Exit Button SC  Restored",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="36",
                event_message="Disarm",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="37",
                event_message="Arm",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="42",
                event_message="Mutual Authentication Enabled",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="43",
                event_message="Mutual Authentication SoftMode",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="44",
                event_message="Mutual Authentication Disabled",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category2,
                event_source="Reader",
                event_code="45",
                event_message="Battery Low",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category3,
                event_source="Reader",
                event_code="46",
                event_message="Event Action Invalid",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="71",
                event_message="Reader OK",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category3,
                event_source="Reader",
                event_code="72",
                event_message="Reader Fail",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="73",
                event_message="Reader Code Program",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="74",
                event_message="Door Sensor Lock",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="75",
                event_message="Door Sensor Unlock",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category2,
                event_source="Reader",
                event_code="76",
                event_message="Prealarm Activated",
                device_zone=1,
                system_alarm=True,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="77",
                event_message="Prealarm Restored",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="8A",
                event_message="GuardTour(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="8B",
                event_message="Engineering(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="8C",
                event_message="VIP(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="8D",
                event_message="Management(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="8E",
                event_message="AccessGrant(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="90",
                event_message="AccessDeny(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="96",
                event_message="DOTL Action(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="97",
                event_message="Door Force Open(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="99",
                event_message="DOTL Restored(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="9A",
                event_message="DFO Restored(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Reader",
                event_code="9B",
                event_message="GrantAccess(EventAction)",
                device_zone=1,
                system_alarm=False,
            ),
        ]
    )


def remove_event_types_reader(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventType.objects.filter(event_source="Reader").delete()


def add_event_types_slave_module(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventCategories = apps.get_model("general", "EventCategories")
    category1 = EventCategories.objects.get(pk=1)
    category2 = EventCategories.objects.get(pk=2)
    category3 = EventCategories.objects.get(pk=3)

    batch_size = 5
    new_events = []

    for i in range(1, 16):
        new_events.extend(
            [
                EventType(
                    event_category_id=category1,
                    event_source="Module",
                    event_code="21",
                    event_message=f"Module {i} Online",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Module",
                    event_code="22",
                    event_message=f"Module {i} Offline",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category2,
                    event_source="Module",
                    event_code="23",
                    event_message=f"Module {i} AC Fail Activated",
                    device_zone=i,
                    system_alarm=True,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Module",
                    event_code="24",
                    event_message=f"Module {i} AC Fail Restored",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category2,
                    event_source="Module",
                    event_code="25",
                    event_message=f"Module {i} Battery Low",
                    device_zone=i,
                    system_alarm=True,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Module",
                    event_code="26",
                    event_message=f"Module {i} Battery Normal",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Module",
                    event_code="27",
                    event_message=f"Module {i} NormalPower+BatteryChargeMode",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Module",
                    event_code="28",
                    event_message=f"Module {i} LowPower+NoBatteryChargeMode",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category2,
                    event_source="Module",
                    event_code="31",
                    event_message=f"Module {i} Fire Activated",
                    device_zone=i,
                    system_alarm=True,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Module",
                    event_code="32",
                    event_message=f"Module {i} Fire Restored",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category2,
                    event_source="Module",
                    event_code="33",
                    event_message=f"Module {i} Tamper Activated",
                    device_zone=i,
                    system_alarm=True,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Module",
                    event_code="34",
                    event_message=f"Module {i} Tamper Restored",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category2,
                    event_source="Module",
                    event_code="35",
                    event_message=f"Module {i} Battery Fail",
                    device_zone=i,
                    system_alarm=True,
                ),
                EventType(
                    event_category_id=category2,
                    event_source="Module",
                    event_code="36",
                    event_message=f"Module {i} Battery Off",
                    device_zone=i,
                    system_alarm=True,
                ),
                EventType(
                    event_category_id=category3,
                    event_source="Module",
                    event_code="41",
                    event_message=f"Module {i} CAN1 Disconnected",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category3,
                    event_source="Module",
                    event_code="42",
                    event_message=f"Module {i} CAN2 Disconnected",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Module",
                    event_code="43",
                    event_message=f"Module {i} CAN1 Reconnected",
                    device_zone=i,
                    system_alarm=False,
                ),
                EventType(
                    event_category_id=category1,
                    event_source="Module",
                    event_code="44",
                    event_message=f"Module {i} CAN2 Reconnected",
                    device_zone=i,
                    system_alarm=False,
                ),
            ]
        )

        if i % batch_size == 0:
            EventType.objects.bulk_create(new_events)
            new_events = []

    if new_events:
        EventType.objects.bulk_create(new_events)


def remove_event_types_slave_module(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventType.objects.filter(event_source="Module").delete()


def add_event_types_audit(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventCategories = apps.get_model("general", "EventCategories")
    category1 = EventCategories.objects.get(pk=1)

    EventType.objects.bulk_create(
        [
            EventType(
                event_category_id=category1,
                event_source="Audit",
                event_code="31",
                event_message="Login ADMIN",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Audit",
                event_code="32",
                event_message="Login USER",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Audit",
                event_code="33",
                event_message="Logout ADMIN",
                device_zone=1,
                system_alarm=False,
            ),
            EventType(
                event_category_id=category1,
                event_source="Audit",
                event_code="34",
                event_message="Logout USER",
                device_zone=1,
                system_alarm=False,
            ),
        ]
    )


def remove_event_types_audit(apps, schema_editor):
    EventType = apps.get_model("general", "EventType")
    EventType.objects.filter(event_source="Audit").delete()


class Migration(migrations.Migration):

    dependencies = [
        ("general", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(
            lambda apps, schema_editor: print("Starting add_categories")
            or add_categories(apps, schema_editor),
            reverse_code=lambda apps, schema_editor: print("Reversing add_categories")
            or remove_categories(apps, schema_editor),
        ),
        migrations.RunPython(
            lambda apps, schema_editor: print("Starting add_event_types_card")
            or add_event_types_card(apps, schema_editor),
            reverse_code=lambda apps, schema_editor: print(
                "Reversing add_event_types_card"
            )
            or remove_event_types_card(apps, schema_editor),
        ),
        migrations.RunPython(
            lambda apps, schema_editor: print("Starting add_event_types_controller")
            or add_event_types_controller(apps, schema_editor),
            reverse_code=lambda apps, schema_editor: print(
                "Reversing add_event_types_controller"
            )
            or remove_event_types_controller(apps, schema_editor),
        ),
        migrations.RunPython(
            lambda apps, schema_editor: print("Starting add_event_types_input")
            or add_event_types_input(apps, schema_editor),
            reverse_code=lambda apps, schema_editor: print(
                "Reversing add_event_types_input"
            )
            or remove_event_types_input(apps, schema_editor),
        ),
        migrations.RunPython(
            lambda apps, schema_editor: print("Starting add_event_types_output")
            or add_event_types_output(apps, schema_editor),
            reverse_code=lambda apps, schema_editor: print(
                "Reversing add_event_types_output"
            )
            or remove_event_types_output(apps, schema_editor),
        ),
        migrations.RunPython(
            lambda apps, schema_editor: print("Starting add_event_types_reader")
            or add_event_types_reader(apps, schema_editor),
            reverse_code=lambda apps, schema_editor: print(
                "Reversing add_event_types_reader"
            )
            or remove_event_types_reader(apps, schema_editor),
        ),
        migrations.RunPython(
            lambda apps, schema_editor: print("Starting add_event_types_slave_module")
            or add_event_types_slave_module(apps, schema_editor),
            reverse_code=lambda apps, schema_editor: print(
                "Reversing add_event_types_slave_module"
            )
            or remove_event_types_slave_module(apps, schema_editor),
        ),
        migrations.RunPython(
            lambda apps, schema_editor: print("Starting add_event_types_audit")
            or add_event_types_audit(apps, schema_editor),
            reverse_code=lambda apps, schema_editor: print(
                "Reversing add_event_types_audit"
            )
            or remove_event_types_audit(apps, schema_editor),
        ),
    ]
