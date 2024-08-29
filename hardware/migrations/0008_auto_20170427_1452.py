# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0007_r385default_data'),
    ]

    operations = [
        migrations.AddField(
            model_name='deviceinputs',
            name='alarm_eventact',
            field=models.IntegerField(null=True, verbose_name='Alarm Activated', blank=True),
        ),
        migrations.AddField(
            model_name='deviceinputs',
            name='fault_eventact',
            field=models.IntegerField(null=True, verbose_name='Fault', blank=True),
        ),
        migrations.AddField(
            model_name='deviceinputs',
            name='global_alarm_eventact',
            field=models.IntegerField(null=True, verbose_name='Global Alarm', blank=True),
        ),
        migrations.AddField(
            model_name='deviceinputs',
            name='global_fault_eventact',
            field=models.IntegerField(null=True, verbose_name='Global Fault', blank=True),
        ),
        migrations.AddField(
            model_name='deviceinputs',
            name='global_restore_eventact',
            field=models.IntegerField(null=True, verbose_name='Global Restore', blank=True),
        ),
        migrations.AddField(
            model_name='deviceinputs',
            name='restore_eventact',
            field=models.IntegerField(null=True, verbose_name='Restore', blank=True),
        ),
        migrations.AddField(
            model_name='devicereaders',
            name='deny_eventact',
            field=models.IntegerField(null=True, verbose_name='Access Denied', blank=True),
        ),
        migrations.AddField(
            model_name='devicereaders',
            name='door_force_eventact',
            field=models.IntegerField(null=True, verbose_name='Door Force Open', blank=True),
        ),
        migrations.AddField(
            model_name='devicereaders',
            name='dotl_eventact',
            field=models.IntegerField(null=True, verbose_name='DOTL', blank=True),
        ),
        migrations.AddField(
            model_name='devicereaders',
            name='dotl_restore_eventact',
            field=models.IntegerField(null=True, verbose_name='DOTL Restore Action', blank=True),
        ),
        migrations.AddField(
            model_name='devicereaders',
            name='engineer_eventact',
            field=models.IntegerField(null=True, verbose_name='Engineer', blank=True),
        ),
        migrations.AddField(
            model_name='devicereaders',
            name='force_open_restore_eventact',
            field=models.IntegerField(null=True, verbose_name='Forced Open Restore Action', blank=True),
        ),
        migrations.AddField(
            model_name='devicereaders',
            name='grant_eventact',
            field=models.IntegerField(null=True, verbose_name='Access Grant', blank=True),
        ),
        migrations.AddField(
            model_name='devicereaders',
            name='guard_tour_eventact',
            field=models.IntegerField(null=True, verbose_name='Guard Tour', blank=True),
        ),
        migrations.AddField(
            model_name='devicereaders',
            name='management_eventact',
            field=models.IntegerField(null=True, verbose_name='Management', blank=True),
        ),
        migrations.AddField(
            model_name='devicereaders',
            name='vip_eventact',
            field=models.IntegerField(null=True, verbose_name='VIP', blank=True),
        ),
    ]
