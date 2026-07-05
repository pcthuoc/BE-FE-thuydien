from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('station', '0054_remove_factor_unique_together'),
    ]

    operations = [
        migrations.AddField(
            model_name='datatransmission',
            name='protocol_type',
            field=models.CharField(
                choices=[
                    ('webservice_01', 'WebService_01 (HTTPS GET JSON)'),
                    ('ftp_02',        'FTP_02 (txt file upload)'),
                ],
                default='webservice_01',
                help_text='Giao thức truyền dữ liệu',
                max_length=20,
            ),
        ),
    ]
