from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.core.validators import MinValueValidator, MaxValueValidator

import calendar


class Uag(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=30)
    description = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.name


class UagScheduleManager(models.Manager):
    def sum_data(self):
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT uag_id_id
                FROM cardholder_uagschedule s
                WHERE (SELECT SUM(x) from UNNEST(s.reader_schedule) as x) > 0
                ORDER BY uag_id_id"""
            )

            result_list = []
            for row in cursor.fetchall():
                p = row[0]
                result_list.append(p)
        return result_list


class UagSchedule(models.Model):
    uag_id = models.ForeignKey(Uag)
    reader_schedule = ArrayField(models.SmallIntegerField())
    objects = UagScheduleManager()


class Department(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50)
    description = models.CharField(max_length=50, blank=True)
    uags = models.ManyToManyField(Uag)

    def __str__(self):
        return self.name


class Mlg(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50)
    description = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.name


class MlgSettings(models.Model):
    mlg_id = models.ForeignKey(Mlg, verbose_name="MLG")
    reader_id = models.ForeignKey(
        "hardware.DeviceReaders", verbose_name="Reader No", default=0
    )
    output_id = models.ForeignKey(
        "hardware.DeviceOutputs", verbose_name="Devices", default=0
    )

    def __str__(self):
        return "{0}: {1}".format(str(self.mlg_id), str(self.reader_id))


class CardholderCard(models.Model):
    STATUS_CHOICES = (
        (1, "Normal"),
        (2, "Blacklisted"),
        (3, "Inactive"),
        (4, "Tracing"),
    )

    DAY_CHOICES = [(x, "0" + str(x)) for x in range(1, 10)] + [
        (x, x) for x in range(10, 32)
    ]
    MONTH_CHOICES = [(x, calendar.month_abbr[x]) for x in range(1, 13)]
    YEAR_CHOICES = [(x, x) for x in range(2015, 3015)]
    HOUR_CHOICES = [(x, "0" + str(x)) for x in range(0, 10)] + [
        (x, x) for x in range(10, 24)
    ]
    MINUTE_CHOICES = [(x, "0" + str(x)) for x in range(0, 10)] + [
        (x, x) for x in range(10, 60)
    ]

    id = models.AutoField(primary_key=True)
    csn = models.CharField(blank=True, unique=True, max_length=32)
    pin = models.IntegerField(null=True, blank=True)
    status = models.SmallIntegerField(choices=STATUS_CHOICES, null=True, blank=True)
    function_code = models.SmallIntegerField(null=True, blank=True)
    uag1 = models.SmallIntegerField(null=True, blank=True)
    uag2 = models.SmallIntegerField(null=True, blank=True)
    uag3 = models.SmallIntegerField(null=True, blank=True)
    uag4 = models.SmallIntegerField(null=True, blank=True)
    mlg = models.ForeignKey(Mlg, on_delete=models.SET_NULL, null=True, blank=True)
    exp_day = models.SmallIntegerField(choices=DAY_CHOICES, null=True, blank=True)
    exp_month = models.SmallIntegerField(choices=MONTH_CHOICES, null=True, blank=True)
    exp_year = models.SmallIntegerField(choices=YEAR_CHOICES, null=True, blank=True)
    exp_hour = models.SmallIntegerField(choices=HOUR_CHOICES, null=True, blank=True)
    exp_minute = models.SmallIntegerField(choices=MINUTE_CHOICES, null=True, blank=True)
    start_day = models.SmallIntegerField(choices=DAY_CHOICES, null=True, blank=True)
    start_month = models.SmallIntegerField(choices=MONTH_CHOICES, null=True, blank=True)
    start_year = models.SmallIntegerField(choices=YEAR_CHOICES, null=True, blank=True)
    start_hour = models.SmallIntegerField(choices=HOUR_CHOICES, null=True, blank=True)
    start_minute = models.SmallIntegerField(
        choices=MINUTE_CHOICES, null=True, blank=True
    )
    lag = models.SmallIntegerField(null=True, blank=True, default=0)
    apb_one = models.SmallIntegerField(null=True, blank=True, default=0)
    apb_two = models.SmallIntegerField(null=True, blank=True, default=0)
    version = models.SmallIntegerField(
        null=True,
        blank=True,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(65535)],
    )

    def __str__(self):
        return self.csn


class Cardholder(models.Model):
    id = models.AutoField(primary_key=True)
    ch_name = models.CharField(max_length=100, blank=True)
    cardholder_no = models.CharField(max_length=12, blank=True)
    card_id = models.IntegerField("Card ID", null=True, blank=True)
    department_id = models.ForeignKey(
        Department, verbose_name="Department", blank=True, null=True
    )

    def __str__(self):
        return self.ch_name
