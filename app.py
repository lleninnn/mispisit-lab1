import sys
import os
from decimal import Decimal, InvalidOperation
from django.apps import AppConfig
from django.conf import settings
from django.urls import path
from django.http import HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.core.management import execute_from_command_line
from django.db import models, transaction as db_transaction
from django.db.models import Sum
from django.views.decorators.http import require_POST
import django

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REVIEW_PRIORITIES = ['Низкий', 'Средний', 'Высокий']


class FraudGuardConfig(AppConfig):
    """Стабильная конфигурация приложения для ORM и миграций."""
    name = __name__
    label = 'fraudguard'
    verbose_name = 'FraudGuard'


# 1. КОНФИГУРАЦИЯ И ПОДКЛЮЧЕНИЕ К БД
if not settings.configured:
    settings.configure(
        DEBUG=True,
        SECRET_KEY=os.environ.get('SECRET_KEY', 'default-insecure-dev-key'),
        ROOT_URLCONF=__name__,
        ALLOWED_HOSTS=['*'],
        INSTALLED_APPS=[
            f'{__name__}.FraudGuardConfig',
            'django.contrib.staticfiles',
        ],
        MIGRATION_MODULES={
            'fraudguard': 'migrations',
        },
        DATABASES={
            'default': {
                'ENGINE': 'django.db.backends.postgresql',
                'NAME': os.environ.get('DB_NAME', 'fraud_db'),
                'USER': os.environ.get('DB_USER', 'postgres'),
                'PASSWORD': os.environ.get('DB_PASSWORD', 'postgres'),
                'HOST': os.environ.get('DB_HOST', 'localhost'),
                'PORT': os.environ.get('DB_PORT', '5432'),
            }
        },
        TEMPLATES=[{
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': [os.path.join(BASE_DIR, 'templates')],
        }],
        STATIC_URL='/static/',
        STATICFILES_DIRS=[
            os.path.join(BASE_DIR, 'static'),
        ],
        DEFAULT_AUTO_FIELD='django.db.models.AutoField',
        TIME_ZONE='Europe/Moscow',
        USE_TZ=True,
    )

django.setup()

# 2. МОДЕЛЬ ДАННЫХ
class Transaction(models.Model):
    """Модель финансовой транзакции для фрод-мониторинга."""
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    sender = models.CharField(max_length=255)
    status = models.CharField(max_length=50, default='На проверке')
    review_priority = models.CharField(
        max_length=20,
        choices=[(priority, priority) for priority in REVIEW_PRIORITIES],
        default='Средний',
        db_default='Средний',
        verbose_name='Приоритет проверки',
    )

    class Meta:
        db_table = 'transactions'


class Notification(models.Model):
    """Внутреннее уведомление эксперта о новой транзакции на проверку."""
    transaction = models.ForeignKey(
        Transaction,
        on_delete=models.CASCADE,
        related_name='notifications',
        db_column='transaction_id',
    )
    message = models.CharField(max_length=500)
    status = models.CharField(max_length=20, default='Новое')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at', '-id']

# 3. ПРЕДСТАВЛЕНИЯ (VIEWS)
def index(request):
    """Главная страница: аналитический дашборд приложения."""
    try:
        total_count = Transaction.objects.count()
        fraud_count = Transaction.objects.filter(status='Фрод').count()
        ok_count = Transaction.objects.filter(status='Ок').count()
        pending_count = Transaction.objects.filter(status='На проверке').count()
        total_amount = Transaction.objects.aggregate(Sum('amount'))['amount__sum'] or Decimal('0.00')
        recent_txs = Transaction.objects.all().order_by('-id')[:5]
    except Exception:
        total_count = fraud_count = ok_count = pending_count = 0
        total_amount = Decimal('0.00')
        recent_txs = []

    context = {
        'total_count': total_count,
        'fraud_count': fraud_count,
        'ok_count': ok_count,
        'pending_count': pending_count,
        'total_amount': total_amount,
        'recent_txs': recent_txs,
        'version': '0.0.7'
    }
    return render(request, 'index.html', context)

def transaction_list(request):
    """Реестр всех транзакций."""
    transactions = Transaction.objects.all().order_by('-id')
    return render(request, 'transaction_list.html', {'transactions': transactions})

def transaction_new(request):
    """Форма регистрации новой транзакции с валидацией данных."""
    error = None
    selected_priority = request.POST.get('review_priority', 'Средний')
    if request.method == 'POST':
        raw_amount = request.POST.get('amount', '').strip()
        sender = request.POST.get('sender', '').strip()

        try:
            amount = Decimal(raw_amount)
            if amount <= 0:
                raise InvalidOperation
            if not sender:
                error = "Укажите наименование отправителя."
            elif selected_priority not in REVIEW_PRIORITIES:
                error = "Выберите корректный приоритет проверки."
            else:
                # Операция и событие о ней сохраняются как единое целое.
                with db_transaction.atomic():
                    tx = Transaction.objects.create(
                        amount=amount,
                        sender=sender,
                        status='На проверке',
                        review_priority=selected_priority,
                    )
                    Notification.objects.create(
                        transaction=tx,
                        message=(
                            f'Зарегистрирована транзакция #{tx.id}. '
                            f'Отправитель: {tx.sender}. Сумма: {tx.amount} ₽. '
                            'Требуется экспертная проверка.'
                        ),
                        status='Новое'
                    )
                return HttpResponseRedirect('/transactions/')
        except InvalidOperation:
            error = "Введите корректную положительную сумму (например: 15000.50)."

    return render(request, 'transaction_form.html', {
        'error': error,
        'priorities': REVIEW_PRIORITIES,
        'selected_priority': selected_priority,
    })

def transaction_detail(request, tx_id):
    """Карточка проверки транзакции и вынесения вердикта аналитиком."""
    try:
        tx = Transaction.objects.get(id=tx_id)
    except Transaction.DoesNotExist:
        return HttpResponseRedirect('/transactions/')

    if tx.status in ['Фрод', 'Ок']:
        return render(request, 'access_denied.html', {'tx': tx})

    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['Фрод', 'Ок']:
            tx.status = new_status
            tx.save()
            return HttpResponseRedirect('/transactions/')

    return render(request, 'transaction_detail.html', {'tx': tx})


def notification_list(request):
    """Экран внутренних уведомлений о транзакциях, ожидающих проверки."""
    notifications = Notification.objects.select_related('transaction').all()
    return render(request, 'notification_list.html', {
        'notifications': notifications,
    })

@require_POST
def notification_read(request, notification_id):
    """Отмечает внутреннее уведомление прочитанным."""
    notification = get_object_or_404(Notification, id=notification_id)

    if notification.status == 'Новое':
        notification.status = 'Прочитано'
        notification.save(update_fields=['status'])

    return HttpResponseRedirect('/notifications/')

def access_denied(request):
    """Отдельная страница ошибочного сценария."""
    return render(request, 'access_denied.html', {})

# 5. МАРШРУТЫ (URLS)
urlpatterns = [
    path('', index),
    path('transactions/', transaction_list),
    path('transactions/new/', transaction_new),
    path('transactions/<int:tx_id>/', transaction_detail),
    path(
        'notifications/<int:notification_id>/read/',
        notification_read,
    ),
    path('notifications/', notification_list),
    path('access-denied/', access_denied),
]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'runserver':
        # На базе 0.0.5 initial-миграция фиксируется без повторного CREATE TABLE.
        execute_from_command_line([
            sys.argv[0], 'migrate', '--fake-initial', '--noinput',
        ])
    execute_from_command_line(sys.argv)