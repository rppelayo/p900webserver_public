# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hardware', '0004_auto_20110101_0025'),
        ('cardholder', '0005_cardholder_department_id'),
    ]

    operations = [
        migrations.CreateModel(
            name='MlgSettings',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('lift_output_id', models.ForeignKey(verbose_name='Lift Controller Output', to='hardware.LiftControllerOutputs')),
                ('mlg_id', models.ForeignKey(verbose_name='MLG', to='cardholder.Mlg')),
            ],
        ),
        migrations.AlterField(
            model_name='cardholder',
            name='cardholder_no',
            field=models.CharField(unique=True, max_length=50, blank=True),
        ),
        migrations.AlterField(
            model_name='cardholdercard',
            name='exp_day',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
        migrations.AlterField(
            model_name='cardholdercard',
            name='exp_hour',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
        migrations.AlterField(
            model_name='cardholdercard',
            name='exp_month',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
        migrations.AlterField(
            model_name='cardholdercard',
            name='exp_year',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
        migrations.AlterField(
            model_name='cardholdercard',
            name='start_day',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
        migrations.AlterField(
            model_name='cardholdercard',
            name='start_hour',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
        migrations.AlterField(
            model_name='cardholdercard',
            name='start_month',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
        migrations.AlterField(
            model_name='cardholdercard',
            name='start_year',
            field=models.SmallIntegerField(null=True, blank=True),
        ),
    ]
