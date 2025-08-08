# Generated manually for UpgradePackage model

from django.db import migrations, models
import django.core.files.storage


class Migration(migrations.Migration):

    dependencies = [
        ('script', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='UpgradePackage',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=255, verbose_name='Package Name')),
                ('package_file', models.FileField(storage=django.core.files.storage.FileSystemStorage(location='/tmp/upload/'), upload_to='upgrade_packages/')),
                ('uploaded_at', models.DateTimeField(auto_now_add=True)),
                ('status', models.CharField(choices=[('pending', 'Pending'), ('processing', 'Processing'), ('completed', 'Completed'), ('failed', 'Failed')], default='pending', max_length=50)),
                ('manifest_data', models.JSONField(blank=True, null=True)),
                ('upgrade_log', models.TextField(blank=True)),
            ],
        ),
    ] 