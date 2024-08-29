# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models
import report.models


class Migration(migrations.Migration):

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='AuditDetails',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True, verbose_name='ID', auto_created=True)),
                ('fieldname', models.CharField(max_length=50, verbose_name='Field Name')),
                ('old_value', models.TextField(verbose_name='Old Value', blank=True)),
                ('new_value', models.TextField(verbose_name='New Value', blank=True)),
            ],
            managers=[
                ('objects', report.models.AuditDetailsManager()),
            ],
        ),
        migrations.CreateModel(
            name='AuditLog',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True, verbose_name='ID', auto_created=True)),
                ('performed_on', models.DateTimeField(verbose_name='Audit Date', auto_now=True)),
                ('ip_address', models.GenericIPAddressField(null=True, verbose_name='IP Address', blank=True)),
                ('user_id', models.CharField(max_length=50, verbose_name='User ID')),
                ('action_type', models.CharField(max_length=50, verbose_name='Type', blank=True)),
                ('content_type', models.CharField(max_length=30, verbose_name='Active Form', blank=True)),
                ('object_repr', models.CharField(max_length=100, verbose_name='Details', blank=True)),
            ],
            managers=[
                ('objects', report.models.AuditLogManager()),
            ],
        ),
        migrations.AddField(
            model_name='auditdetails',
            name='audit_id',
            field=models.ForeignKey(to='report.AuditLog', verbose_name='Audit ID'),
        ),
    ]
