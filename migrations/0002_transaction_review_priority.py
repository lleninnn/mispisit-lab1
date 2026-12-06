from django.db import migrations, models


class Migration(migrations.Migration):
    """Добавляет приоритет проверки и заполняет существующие записи."""

    dependencies = [
        ('fraudguard', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='transaction',
            name='review_priority',
            field=models.CharField(
                choices=[
                    ('Низкий', 'Низкий'),
                    ('Средний', 'Средний'),
                    ('Высокий', 'Высокий'),
                ],
                db_default='Средний',
                default='Средний',
                max_length=20,
                verbose_name='Приоритет проверки',
            ),
        ),
    ]
