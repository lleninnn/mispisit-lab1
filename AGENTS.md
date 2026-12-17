# AGENTS.md

## Проект

FraudGuard — учебная система экспертного фрод-мониторинга транзакций.

Стек: Python 3.10, Django 5.0.3, PostgreSQL 18, Grafana 11.4.0, Docker Compose.

Запуск: `docker compose up -d`, адрес http://localhost:8080.

Проверка: сценарий `docs/testing.md`.

## Структура

- `app.py` — настройки, модели, представления и маршруты;
- `migrations/` — миграции Django;
- `templates/` и `static/` — интерфейс;
- `grafana/provisioning/` — настройка Grafana;
- `docs/` — документация и скриншоты;
- `docker-compose.yml` — сервисы и тома.

## Команды

Локальная сборка:

```bash
docker buildx build --platform linux/amd64 -t lleninnn/mispisit-lab1:0.0.7 --load .
docker compose up -d --force-recreate app
```

Проверка моделей и миграций:

```bash
docker compose exec app python app.py showmigrations fraudguard
docker compose exec app python app.py makemigrations --check --dry-run
```

## Обязательные правила

- Не менять платформу и не добавлять директиву `build` в Compose.
- Не редактировать старые миграции; изменения схемы делать новой миграцией.
- Не перезаписывать опубликованные Docker-теги и не удалять ветки лабораторных.
- Не публиковать PostgreSQL наружу.
- Не добавлять `backup/`, секреты и реальные данные в Git.
- Не выполнять `docker compose down -v` без предварительно проверенной копии.
- Не выдавать незапущенные команды и неснятые скриншоты за проверенные.
- После изменения кода пройти `docs/testing.md` и обновить документацию.
- Сохранять сервисы `backup` и `restore` с профилем `tools`.
- Не реализовывать задачи из списка развития без отдельного запроса.