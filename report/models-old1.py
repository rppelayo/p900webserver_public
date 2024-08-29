from django.db import models
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType


# Create your models here.

class AuditLogManager(models.Manager):
    use_in_migrations = True

    def log_action(self, ip_address, user_id, action_type, content_type, object_repr):
        print('------- Audit log -------', content_type, object_repr)
        e = self.model(None, None, ip_address, user_id, action_type, content_type, object_repr)
        e.save()
        return e

class AuditLog(models.Model):
    performed_on = models.DateTimeField('Audit Date', auto_now = True)
    ip_address = models.GenericIPAddressField('IP Address', null = True, blank = True)
    user_id = models.CharField('User ID', max_length = 50)
    action_type = models.CharField('Type', max_length = 50, blank = True)
    content_type = models.CharField('Active Form', max_length = 30, blank = True)
    object_repr = models.CharField('Details', max_length = 100, blank = True)

    objects = AuditLogManager()

class AuditDetailsManager(models.Manager):
    use_in_migrations = True

    def log_details(self, audit_id, fieldname, old_value, new_value):
        print('------- Audit log_details called -------')
        e = self.model(None, audit_id, fieldname, old_value, new_value)
        e.save()

class AuditDetails(models.Model):
    audit_id = models.ForeignKey(AuditLog, verbose_name = 'Audit ID')
    fieldname = models.CharField('Field Name', max_length = 50)
    old_value = models.TextField('Old Value', blank = True)
    new_value = models.TextField('New Value', blank = True)

    objects = AuditDetailsManager()

class EventReport(models.Model):
    class Meta:
        permissions = (
            #("view_eventreport", "Can view event report"),
            #("change_eventreport", "Can change event report"),
            #("delete_eventreport", "Can delete event report"),
            #("add_eventreport", "Can add event report"),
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
