from django.db import models

# Create your models here.

class Holiday(models.Model):
    holiday_id = models.AutoField(primary_key = True)
    holiday_datetime = models.DateField()
    description = models.CharField(max_length = 40)
    holiday_year = models.IntegerField(null = True, blank = True)
    holiday_month = models.IntegerField(null = True, blank = True)
    holiday_day = models.IntegerField(null = True, blank = True)

    def __str__(self):
        return self.description

class AccessSchedules(models.Model):
    id = models.AutoField(primary_key = True)
    name = models.CharField(max_length = 50)
    #schedule_type = models.IntegerField()

    def __str__(self):
        return self.name
        
class AccessSchedulesTimingsManager(models.Manager):
    def sum_data(self):
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT schedule_id from setting_accessschedulestimings
                WHERE start_hr1>0 or start_hr2>0 or start_hr3>0 or start_hr4>0
                OR start_min1>0 or start_min2>0 or start_min3>0 or start_min4>0
                OR end_hr1>0 or end_hr2>0 or end_hr3>0 or end_hr4>0
                OR end_min1>0 or end_min2>0 or end_min3>0 or end_min4>0
                GROUP BY schedule_id
                ORDER BY schedule_id""")
                
            result_list = []
            for row in cursor.fetchall():
                #p = self.model(schedule_id = row[0])
                p = row[0]
                result_list.append(p) 
        return result_list        
        
class AccessSchedulesTimings(models.Model):
    Week_Day_Choices = (
        (1, 'Monday'),
        (2, 'Tuesday'),
        (3, 'Wednesday'),
        (4, 'Thursday'),
        (5, 'Friday'),
        (6, 'Saturday'),
        (7, 'Sunday'),
        (8, 'Holiday'),
    )

    Hour_choices = ([(x, '0' + str(x)) for x in range(0, 10)] + [(x, x) for x in range(10, 24)])
    Min_choices = ([(x, '0' + str(x)) for x in range(0, 10)] + [(x, x) for x in range(10, 60)])
	
    objects = AccessSchedulesTimingsManager()
    #schedule_id = models.ForeignKey(AccessSchedules)
    schedule_id = models.IntegerField()
    day_of_week = models.IntegerField(null = True, blank = True, choices = Week_Day_Choices)
    start_hr1 = models.IntegerField(null = True, blank = True, choices = Hour_choices)
    start_hr2 = models.IntegerField(null = True, blank = True, choices = Hour_choices)
    start_hr3 = models.IntegerField(null = True, blank = True, choices = Hour_choices)
    start_hr4 = models.IntegerField(null = True, blank = True, choices = Hour_choices)
    start_min1 = models.IntegerField(null = True, blank = True, choices = Min_choices)
    start_min2 = models.IntegerField(null = True, blank = True, choices = Min_choices)
    start_min3 = models.IntegerField(null = True, blank = True, choices = Min_choices)
    start_min4 = models.IntegerField(null = True, blank = True, choices = Min_choices)
    end_hr1 = models.IntegerField(null = True, blank = True, choices = Hour_choices)
    end_hr2 = models.IntegerField(null = True, blank = True, choices = Hour_choices)
    end_hr3 = models.IntegerField(null = True, blank = True, choices = Hour_choices)
    end_hr4 = models.IntegerField(null = True, blank = True, choices = Hour_choices)
    end_min1 = models.IntegerField(null = True, blank = True, choices = Min_choices)
    end_min2 = models.IntegerField(null = True, blank = True, choices = Min_choices)
    end_min3 = models.IntegerField(null = True, blank = True, choices = Min_choices)
    end_min4 = models.IntegerField(null = True, blank = True, choices = Min_choices)

class Guidance(models.Model):
    id = models.AutoField(primary_key = True)
    name = models.CharField(max_length = 12)
    guide_memo = models.TextField(blank = True)

    def __str__(self):
        return self.name

class EventTrigger(models.Model):
    id = models.AutoField(primary_key = True)
    object = models.IntegerField(null = True, blank = True)
    object_id = models.CharField(max_length = 50)
    event_type = models.IntegerField(null = True, blank = True)
    action_sequence = models.IntegerField(null = True, blank = True) 

    def __str__(self):
        return self.name