# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import jsonfield.fields


class Migration(migrations.Migration):

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='EventCategories',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True)),
                ('name', models.CharField(blank=True, verbose_name='Name', max_length=50)),
                ('back_color', models.CharField(verbose_name='Background Colour', max_length=10)),
                ('icon_color', models.CharField(verbose_name='Icon Colour', max_length=10)),
                ('priority', models.IntegerField(default = 0)),
                ('raise_alert', models.NullBooleanField(verbose_name='Raised Alarm')),
                ('importance_level', models.IntegerField(blank=True, verbose_name='Alarm Importance Level', null=True)),
                ('icon_name', models.CharField(blank=True, verbose_name='Icon', max_length=50)),
                ('popup', models.BooleanField(verbose_name='Show Toast')),
                ('popup_prop', jsonfield.fields.JSONField(blank=True, null=True)),
                ('alert_sound', models.CharField(blank=True, verbose_name='Sound File', max_length=50)),
                ('system_categories', models.BooleanField(default=False)),
                ('alert_sound_on', models.NullBooleanField(verbose_name='Alarm Sound On')),
                ('alert_sound_repeat', models.NullBooleanField(verbose_name='Alarm Sound Repeat')),
                ('redirect_floorplan', models.BooleanField(verbose_name='Redirect to Floorplan')),
                ('floorplan_icon_colour1', models.CharField(blank=True, max_length=10)),
                ('floorplan_icon_colour2', models.CharField(blank=True, max_length=10)),
            ],
        ),
        migrations.CreateModel(
            name='EventType',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True)),
                ('controller_type', models.CharField(blank=True, max_length=12)),
                ('event_source', models.CharField(choices=[('Controller', 'Controller'), ('Reader', 'Reader'), ('Input', 'Input'), ('Output', 'Output'), ('AlarmInput', 'AlarmInput'), ('Debug', 'Debug'), ('Card', 'Card')], max_length=12)),
                ('event_code', models.CharField(max_length=12)),
                ('event_message', models.CharField(blank=True, max_length=40)),
                ('device_zone', models.SmallIntegerField()),
                ('system_alarm', models.BooleanField(default=False)),
                ('event_category_id', models.ForeignKey(blank=True, to='general.EventCategories', null=True)),
            ],
        ),
    ]
