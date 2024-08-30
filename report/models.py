from django.db import models
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.forms.models import model_to_dict

from pathlib import Path
import globals

# Create your models here.


class AuditLogManager(models.Manager):
    use_in_migrations = True

    def log_action(self, ip_address, user_id, action_type, content_type, object_repr):
        print("------- Audit log -------", content_type, object_repr)
        e = self.model(
            None, None, ip_address, user_id, action_type, content_type, object_repr
        )
        e.save()
        return e


class AuditLog(models.Model):
    performed_on = models.DateTimeField("Audit Date", auto_now=True)
    ip_address = models.GenericIPAddressField("IP Address", null=True, blank=True)
    user_id = models.CharField("User ID", max_length=50)
    action_type = models.CharField("Type", max_length=50, blank=True)
    content_type = models.CharField("Active Form", max_length=30, blank=True)
    object_repr = models.CharField("Details", max_length=100, blank=True)

    objects = AuditLogManager()


class AuditDetailsManager(models.Manager):
    use_in_migrations = True

    def log_details(self, audit_id, fieldname, old_value, new_value):
        print("------- Audit log_details called -------")
        e = self.model(None, audit_id, fieldname, old_value, new_value)
        e.save()


class AuditDetails(models.Model):
    audit_id = models.ForeignKey(AuditLog, verbose_name="Audit ID")
    fieldname = models.CharField("Field Name", max_length=50)
    old_value = models.TextField("Old Value", blank=True)
    new_value = models.TextField("New Value", blank=True)

    objects = AuditDetailsManager()


class EventReport(models.Model):
    class Meta:
        permissions = (
            # ("view_eventreport", "Can view event report"),
            # ("change_eventreport", "Can change event report"),
            # ("delete_eventreport", "Can delete event report"),
            # ("add_eventreport", "Can add event report"),
        )


class AccessGroupReport(models.Model):
    class Meta:
        permissions = ()


class CardholderReport(models.Model):
    class Meta:
        permissions = ()


class MatrixReport(models.Model):
    class Meta:
        permissions = ()


class ScriptLogManager(models.Manager):
    use_in_migrations = True

    def script_report_log(
        self, scriptid, status, devicetype, deviceid, card_no, eventcode, scriptname
    ):

        data_folder = Path(globals.COUNTER_FILE_PATH)
        file_name = data_folder / "script_record_id.txt"

        last_obj = ScriptAuditLog.objects.last()

        if last_obj is None:
            print("-- Script log last record null --")
            script_record_id = 1
            globals.SCRIPT_RECORD_COUNTER = 0
            print("FIRST SCRIPT RECORD ID", globals.SCRIPT_RECORD_COUNTER)
        else:
            if globals.SCRIPT_RECORD_COUNTER < 0:
                obj = model_to_dict(last_obj)
                globals.SCRIPT_RECORD_COUNTER = obj["script_record_id"]
                print("LAST DB SCRIPT RECORD ID", globals.SCRIPT_RECORD_COUNTER)

            globals.SCRIPT_RECORD_COUNTER = globals.SCRIPT_RECORD_COUNTER + 1
            if globals.SCRIPT_RECORD_COUNTER > 2500:
                globals.SCRIPT_RECORD_COUNTER = 1

            script_record_id = globals.SCRIPT_RECORD_COUNTER
            print("script record id", script_record_id)

        e = self.model(
            None,
            script_record_id,
            scriptid,
            status,
            devicetype,
            deviceid,
            card_no,
            eventcode,
            scriptname,
        )
        e.save()
        with open(file_name, "w") as f:
            f.write(str(globals.SCRIPT_RECORD_COUNTER))
            print("SCRIPT_RECORD_COUNTER", globals.SCRIPT_RECORD_COUNTER)

        return e


class ScriptAuditLog(models.Model):
    date_time = models.DateTimeField("Script Date", auto_now=True)
    script_record_id = models.SmallIntegerField(default=0, primary_key=True)
    scriptid = models.SmallIntegerField(default=0)
    status = models.CharField(max_length=20)
    devicetype = models.SmallIntegerField(default=0)
    deviceid = models.SmallIntegerField(default=0)
    card_no = models.CharField(blank=True, max_length=32)
    eventcode = models.SmallIntegerField(default=0)
    scriptname = models.CharField(max_length=80)

    objects = ScriptLogManager()


class ApiLogManager(models.Manager):
    use_in_migrations = True

    def api_report_log(
        self,
        devicetype,
        api_deviceid,
        api_card_no,
        api_ip_addr,
        api_name,
        api_old_value,
        api_new_value,
    ):
        device_types = dict(
            {
                -1: "Undefined",
                0: "Controller",
                1: "Reader",
                2: "Input",
                3: "Output",
                4: "Slave Reader",
                5: "Card",
            }
        )
        print("------- API log -------", devicetype, api_deviceid)

        data_folder = Path(globals.COUNTER_FILE_PATH)
        file_name = data_folder / "api_record_id.txt"

        last_obj = ApiAuditLog.objects.last()
        if last_obj is None:
            api_record_id = 1
            globals.API_RECORD_COUNTER = 0
            print("FIRST API RECORD ID", globals.API_RECORD_COUNTER)
        else:
            if globals.API_RECORD_COUNTER < 0:
                obj = model_to_dict(last_obj)
                globals.API_RECORD_COUNTER = obj["api_record_id"]
                print("LAST API DB RECORD ID", globals.API_RECORD_COUNTER)

            globals.API_RECORD_COUNTER = globals.API_RECORD_COUNTER + 1
            if globals.API_RECORD_COUNTER > 2500:
                globals.API_RECORD_COUNTER = 1

            api_record_id = globals.API_RECORD_COUNTER

        print("api record id", api_record_id)
        if devicetype > 5:
            devicetype = 0

        api_devicetype = device_types[devicetype]

        e = self.model(
            None,
            api_record_id,
            api_devicetype,
            api_deviceid,
            api_card_no,
            api_ip_addr,
            api_name,
            api_old_value,
            api_new_value,
        )
        e.save()
        with open(file_name, "w") as f:
            f.write(str(globals.API_RECORD_COUNTER))
            print("API_RECORD_COUNTER", globals.API_RECORD_COUNTER)

        return e


class ApiAuditLog(models.Model):
    api_date_time = models.DateTimeField("API Date", auto_now=True)
    api_record_id = models.SmallIntegerField(default=0, primary_key=True)
    api_devicetype = models.CharField(blank=True, max_length=15)
    api_deviceid = models.SmallIntegerField(default=0)
    api_card_no = models.CharField(blank=True, max_length=32)
    api_ip_addr = models.GenericIPAddressField("IP Address", null=True, blank=True)
    api_name = models.CharField(max_length=80)
    api_old_value = models.TextField("Old Value", blank=True)
    api_new_value = models.TextField("New Value", blank=True)

    objects = ApiLogManager()
