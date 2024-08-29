# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('general', '0003_eventtype_data'),
    ]

    operations = [
        migrations.RunSQL("SELECT setval('general_eventcategories_id_seq', (SELECT MAX(id) FROM general_eventcategories) + 1)"),
    ]
