# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0019_firmware'),
    ]

    operations = [
        migrations.CreateModel(
            name='DeviceReadersAction',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('reader_id', models.ForeignKey(default=0, verbose_name='Reader No', to='hardware.DeviceReaders')),
                ('grant_action', models.SmallIntegerField(blank=True, null=True, verbose_name='Access Grant Action', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('deny_action', models.SmallIntegerField(blank=True, null=True, verbose_name='Access Denied Action', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('guard_tour_action', models.SmallIntegerField(blank=True, null=True, verbose_name='Guard Tour Action', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('engineer_action', models.SmallIntegerField(blank=True, null=True, verbose_name='Engineer Action', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('vip_action', models.SmallIntegerField(blank=True, null=True, verbose_name='VIP Action', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('management_action', models.SmallIntegerField(blank=True, null=True, verbose_name='Management Action', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('dotl_action', models.SmallIntegerField(blank=True, null=True, verbose_name='DOTL Action', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('door_force_action', models.SmallIntegerField(blank=True, null=True, verbose_name='Door Force Open Action', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('dotl_restore_action', models.SmallIntegerField(blank=True, null=True, verbose_name='DOTL Restore Action', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('force_open_restore_action', models.SmallIntegerField(blank=True, null=True, verbose_name='Forced Open Restore Action', choices=[(0, 'Event Action'), (1, 'Script')])),
                ('grant_script', models.IntegerField(null=True, verbose_name='Access Grant Script', blank=True)),
                ('deny_script', models.IntegerField(null=True, verbose_name='Access Denied Script', blank=True)),
                ('guard_tour_script', models.IntegerField(null=True, verbose_name='Guard Tour Script', blank=True)),
                ('engineer_script', models.IntegerField(null=True, verbose_name='Engineer Script', blank=True)),
                ('vip_script', models.IntegerField(null=True, verbose_name='VIP Script', blank=True)),
                ('management_script', models.IntegerField(null=True, verbose_name='Management Script', blank=True)),
                ('dotl_script', models.IntegerField(null=True, verbose_name='DOTL Script', blank=True)),
                ('door_force_script', models.IntegerField(null=True, verbose_name='Door Force Open  Script', blank=True)),
                ('dotl_restore_script', models.IntegerField(null=True, verbose_name='DOTL Restore Script', blank=True)),
                ('force_open_restore_script', models.IntegerField(null=True, verbose_name='Forced Open Restore Script', blank=True)), 
            ],
        ),
    ]
