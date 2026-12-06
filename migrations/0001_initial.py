from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    """Исходная схема таблиц, существовавших в выпуске 0.0.5."""

    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Transaction',
            fields=[
                ('id', models.AutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name='ID',
                )),
                ('amount', models.DecimalField(decimal_places=2, max_digits=15)),
                ('sender', models.CharField(max_length=255)),
                ('status', models.CharField(default='На проверке', max_length=50)),
            ],
            options={
                'db_table': 'transactions',
            },
        ),
        migrations.CreateModel(
            name='Notification',
            fields=[
                ('id', models.AutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name='ID',
                )),
                ('message', models.CharField(max_length=500)),
                ('status', models.CharField(default='Новое', max_length=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('transaction', models.ForeignKey(
                    db_column='transaction_id',
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='notifications',
                    to='fraudguard.transaction',
                )),
            ],
            options={
                'db_table': 'notifications',
                'ordering': ['-created_at', '-id'],
            },
        ),
    ]
