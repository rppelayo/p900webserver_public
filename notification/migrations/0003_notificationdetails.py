# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('general', '0003_eventtype_data'),
        ('notification', '0002_auto_20160609_1504'),
    ]

    operations = [
        migrations.CreateModel(
            name='NotificationDetails',
            fields=[
                ('id', models.AutoField(serialize=False, auto_created=True, verbose_name='ID', primary_key=True)),
                ('event_source', models.IntegerField()),
                ('source_id', models.IntegerField()),
                ('schedule_id', models.IntegerField()),
                ('method', models.IntegerField(default=2)),
                ('eventtype_id', models.ForeignKey(to='general.EventType')),
                ('notification_id', models.ForeignKey(to='notification.Notifications')),
            ],
        ),
    ]
