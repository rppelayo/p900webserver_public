from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.core.validators import MinValueValidator, MaxValueValidator

import calendar

# Create your models here.


class Uag(models.Model):
    id = models.AutoField(primary_key = True)
    name = models.CharField(max_length = 30)
    description = models.CharField(max_length = 50, blank = True)

    def __str__(self):
        return self.name


class UagScheduleManager(models.Manager):
    def sum_data(self):
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT uag_id_id
                FROM cardholder_uagschedule s
                WHERE (SELECT SUM(x) from UNNEST(s.reader_schedule) as x) > 0
                ORDER BY uag_id_id""")
                
            result_list = []
            for row in cursor.fetchall():
                #p = self.model(schedule_id = row[0])
                p = row[0]
                result_list.append(p) 
        return result_list        
        
class UagSchedule(models.Model):
    uag_id = models.ForeignKey(Uag)
    reader_schedule = ArrayField(models.SmallIntegerField())
    objects = UagScheduleManager()

class Department(models.Model):
    id = models.AutoField(primary_key = True)
    name = models.CharField(max_length = 50)
    description = models.CharField(max_length = 50, blank = True)
    uags = models.ManyToManyField(Uag)

    def __str__(self):
        return self.name


class Mlg(models.Model):
    id = models.AutoField(primary_key = True)
    name = models.CharField(max_length = 50)
    description = models.CharField(max_length = 200, blank = True)

    def __str__(self):
        return self.name


class MlgSettings(models.Model):
    mlg_id = models.ForeignKey(Mlg, verbose_name = 'MLG')
    #lift_output_id = models.ForeignKey('hardware.LiftControllerOutputs', verbose_name = 'Lift Controller Output')
    reader_id = models.ForeignKey('hardware.DeviceReaders', verbose_name = 'Reader No', default = 0)
    output_id = models.ForeignKey('hardware.DeviceOutputs', verbose_name = 'Devices', default = 0)

    def __str__(self):
        return "{0}: {1}".format(str(self.mlg_id), str(self.reader_id))


class CardholderCard(models.Model):
    Status = (
        (1, 'Normal'),
        (2, 'Blacklisted'),
        (3, 'Inactive'),
        (4, 'Tracing'),
    )

    Boolean_choices = (
        (None,' '),
        (True,'Yes'),
        (False,'No')
    )

    Day_choices = ([(x, '0' + str(x)) for x in range(1, 10)] + [(x, x) for x in range(10, 32)])
    Month_choices = ([(x, calendar.month_abbr[x]) for x in range(1, 13)])
    Year_choices = ([(x, x) for x in range(2015, 2066)])
    Hour_choices = ([(x, '0' + str(x)) for x in range(0, 10)] + [(x, x) for x in range(10, 24)])
    Minute_choices = ([(x, '0' + str(x)) for x in range(0, 10)] + [(x, x) for x in range(10, 59)])

    id = models.AutoField(primary_key = True)
    #cardholder_id = models.ForeignKey(Cardholder)
    #csn = ArrayField(models.IntegerField(), unique = True)
    csn = models.CharField(blank = True, unique = True, max_length = 32)
    pin = models.IntegerField(null = True, blank = True)
    status = models.SmallIntegerField(choices = Status, null = True, blank = True)
    function_code = models.SmallIntegerField(null = True, blank = True)
    #is_isolate = models.NullBooleanField(choices = Boolean_choices)
    #is_access = models.NullBooleanField(choices = Boolean_choices)
    #is_guardtour = models.NullBooleanField(choices = Boolean_choices)
    #is_engineering = models.NullBooleanField(choices = Boolean_choices)
    #is_vip = models.NullBooleanField(choices = Boolean_choices)
    #is_management = models.NullBooleanField(choices = Boolean_choices)
    #is_visitor = models.NullBooleanField(choices = Boolean_choices)
    #is_handicap = models.NullBooleanField(choices = Boolean_choices)
    #is_carpark = models.NullBooleanField(choices = Boolean_choices)
    uag1 = models.SmallIntegerField(null = True, blank = True)
    uag2 = models.SmallIntegerField(null = True, blank = True)
    uag3 = models.SmallIntegerField(null = True, blank = True)
    uag4 = models.SmallIntegerField(null = True, blank = True)
    #mlg = models.ForeignKey(Mlg, null = True, blank = True)
    mlg = models.ForeignKey(Mlg, on_delete = models.SET_NULL, null = True, blank = True)
    exp_day = models.SmallIntegerField(null = True, blank = True)
    exp_month = models.SmallIntegerField(null = True, blank = True)
    exp_year = models.SmallIntegerField(null = True, blank = True)
    exp_hour = models.SmallIntegerField(null = True, blank = True)
    exp_minute = models.SmallIntegerField(null = True, blank = True)
    start_day = models.SmallIntegerField(null = True, blank = True)
    start_month = models.SmallIntegerField(null = True, blank = True)
    start_year = models.SmallIntegerField(null = True, blank = True)
    start_hour = models.SmallIntegerField(null = True, blank = True)
    start_minute = models.SmallIntegerField(null = True, blank = True)
    lag = models.SmallIntegerField(null = True, blank = True, default = 0)
    apb_one = models.SmallIntegerField(null = True, blank = True, default = 0)
    apb_two = models.SmallIntegerField(null = True, blank = True, default = 0)
    version = models.SmallIntegerField(null = True, blank = True, default = 0, validators=[MinValueValidator(0), MaxValueValidator(65535)])

    def __str__(self):
        return self.csn


class Cardholder(models.Model):
    id = models.AutoField(primary_key = True)
    ch_name = models.CharField(max_length = 100, blank = True)
    cardholder_no = models.CharField(max_length = 12, blank = True)
    card_id = models.IntegerField('Card ID', null = True, blank = True)
    department_id = models.ForeignKey(Department, verbose_name = 'Department', blank = True, null = True)

    def __str__(self):
        return self.ch_name
        