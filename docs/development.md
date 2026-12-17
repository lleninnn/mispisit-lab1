# Руководство разработчика FraudGuard

## 1. Стек и запуск

Проект использует Python 3.10, Django 5.0.3, PostgreSQL 18, Grafana 11.4.0 и Docker Compose. Основной код находится в `app.py`; интерфейс построен на Django Templates, Bootstrap, DataTables и Chart.js.

Запуск опубликованной версии:

```bash
git clone -b lab7 https://gitverse.ru/lleninnn/mispisit-lab1
cd mispisit-lab1
docker compose up -d
```

Приложение доступно по адресу http://localhost:8080. Compose не содержит директиву `build`, поэтому для обычного запуска исходный код не собирается.

## 2. Цикл разработки

Изменения исходников не попадают в работающий контейнер автоматически. Для локальной проверки пересоберите образ без публикации:

```bash
docker buildx build --platform linux/amd64 -t lleninnn/mispisit-lab1:0.0.7 --load .
docker compose up -d --force-recreate app
docker compose logs --tail=100 app
```

Перед выпуском пройдите `docs/testing.md`. Публикация production-образа:

```bash
docker buildx build --platform linux/amd64 -t lleninnn/mispisit-lab1:0.0.7 --push .
```

После публикации тег считается неизменяемым. Теги `0.0.1`–`0.0.6` и прежние ветки необходимы для проверки и отката.

## 3. Структура проекта

```text
mispisit-lab1/
├── app.py                         # Настройки Django, модели, представления и маршруты
├── requirements.txt               # Python-зависимости
├── Dockerfile                     # Production-образ приложения
├── docker-compose.yml             # App, PostgreSQL, Grafana, backup и restore
├── migrations/                    # Django Migrations
├── templates/                     # HTML-шаблоны
├── static/                        # Локальные CSS, JS, шрифты и favicon
├── grafana/provisioning/          # Datasource и dashboard Grafana
├── docs/
│   ├── user-guide.md              # Руководство пользователя
│   ├── operations.md              # Эксплуатация и восстановление
│   ├── development.md             # Этот документ
│   ├── testing.md                 # Приёмочная проверка
│   └── images/                    # Реальные скриншоты интерфейса
├── README.md                      # Описание и быстрая установка
├── CHANGELOG.md                   # История выпусков
├── CONTRIBUTING.md                # Правила участия
├── AGENTS.md                      # Правила для ИИ-агентов
└── LICENSE                        # Лицензия проекта
```

## 4. Правила изменений

- Новые ветки создаются от актуального `main`.
- Учебные выпуски выполняются в ветках `labN`; текущий выпуск — `lab7`.
- Коммиты начинаются с типа: `feat:`, `fix:`, `docs:`, `refactor:` или `chore:`.
- Одна ветка содержит одну логически завершённую работу.
- Старые миграции не редактируются. Изменение схемы оформляется новой миграцией.
- `docker-compose.yml` использует опубликованный образ; директиву `build` не добавлять.
- Порт PostgreSQL наружу не публиковать.
- `backup/`, `.env`, пароли, токены и реальные данные не добавлять в Git.
- `docker compose down -v` использовать только в контрольном восстановлении после проверки копии.
- После изменения интерфейса приложить актуальный скриншот и обновить пользовательскую документацию.

## 5. Проверки перед Pull Request

```bash
docker compose exec app python app.py showmigrations fraudguard
docker compose exec app python app.py makemigrations --check --dry-run
```

Ожидается `No changes detected`. Затем необходимо:

1. пройти `docs/testing.md`;
2. проверить отсутствие ошибок в логах;
3. проверить основные страницы в браузере;
4. при изменении копирования выполнить контрольные `backup` и `restore`;
5. обновить `README.md`, `CHANGELOG.md` и связанные документы.

Автотесты в версии `0.0.7` не добавлены.

## 6. Pull Request и задачи

Pull Request создаётся из рабочей ветки в `main`. В описании указываются назначение изменения, выполненные проверки и скриншот интерфейса, если он изменился. После слияния ветку `lab7` не удалять.

Ошибки и предложения развития регистрируются в трекере репозитория:

https://gitverse.ru/lleninnn/mispisit-lab1/issues

В задаче указываются шаги воспроизведения, ожидаемый и фактический результат, окружение и логи без секретов. Задачи на развитие дополнительно содержат критерии готовности и примерную оценку объёма.